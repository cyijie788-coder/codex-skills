#!/usr/bin/env python3
"""Sync one finished local article. Default: read-only remote preflight; --execute writes."""
from __future__ import annotations
import argparse, copy, difflib, fcntl, json, os, re, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import yaml
from prepare_feishu_source import Article, SyncError, digest, parse_xml, split_frontmatter

DEFAULT_ROOT=''
INLINE_TAGS={'span','b','em','u','del','a','br','code','latex','cite'}
TEXT_CONTAINERS=INLINE_TAGS|{'p','title'}|{'h'+str(depth) for depth in range(1,10)}

class LarkCli:
    def __init__(self,cwd): self.cwd=Path(cwd)
    def run(self,*args,stdin=None):
        env=os.environ.copy()
        env.update(LARKSUITE_CLI_NO_UPDATE_NOTIFIER='1',LARKSUITE_CLI_NO_SKILLS_NOTIFIER='1')
        p=subprocess.run(['lark-cli',*args,'--as','user','--format','json'],input=stdin,
                         text=True,capture_output=True,cwd=self.cwd,env=env)
        raw=p.stdout.strip() if p.returncode==0 else p.stderr.strip() or p.stdout.strip()
        try: result=json.loads(raw)
        except json.JSONDecodeError as exc: raise SyncError(f'lark-cli返回无法读取，退出码{p.returncode}') from exc
        if p.returncode or result.get('ok') is not True:
            error=result.get('error',{})
            raise SyncError(json.dumps({'exit_code':p.returncode,**error},ensure_ascii=False))
        data=result.get('data',{})
        if data.get('result') in {'partial_success','failed'}:
            raise SyncError(json.dumps(data,ensure_ascii=False))
        if data.get('warnings'):
            raise SyncError('飞书返回降级或未完成提示，需回读核对：'+json.dumps(data['warnings'],ensure_ascii=False))
        return data

def exact_one(items,title):
    matches=[x for x in items if x.get('title')==title]
    if len(matches)>1: raise SyncError('同层出现多篇同名文章，请指定飞书链接：'+title)
    return matches[0] if matches else None

def atomic_json(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=path.parent,delete=False) as f:
        json.dump(data,f,ensure_ascii=False,indent=2); f.write('\n'); name=f.name
    Path(name).replace(path)

class Journal:
    def __init__(self,path,source,execute):
        self.path=path; self.execute=execute
        self.data=json.loads(path.read_text()) if path.is_file() else {}
        if self.data.get('source') not in {None,str(source)}: raise SyncError('状态文件属于其他本地文章。')
        self.data['source']=str(source)
    def write(self,stage,**kwargs):
        self.data.update(kwargs,stage=stage)
        if self.execute: atomic_json(self.path,self.data)

def expand_document(document):
    tree=parse_xml(document.get('content',''))
    refs=document.get('reference_map',{})
    for element in tree.iter():
        ref=element.get('ref')
        if not ref: continue
        for group in refs.values():
            attrs=group.get(ref) if isinstance(group,dict) else None
            if isinstance(attrs,dict):
                for key,value in attrs.items():
                    if isinstance(value,(str,int,float)) and key!='data': element.set(key,str(value))
    return tree

def blocks(tree):
    result=[]
    for node in tree:
        if node.tag=='title': continue
        if node.tag=='p' and len(node)==1 and node[0].tag in {'img','source'} and not (node.text or '').strip() and not (node[0].tail or '').strip():
            result.append(node[0])
        else: result.append(node)
    return result

def block_id(element,end=False):
    own=element.get('block-id') or element.get('block_id') or element.get('id')
    if own: return own
    # Feishu serializes lists as ID-less wrappers around editable list items.
    if element.tag in {'ul','ol'}:
        children=list(element)
        for child in reversed(children) if end else children:
            found=block_id(child,end=end)
            if found: return found
    return None

def comparable_node(node):
    node=copy.deepcopy(node)
    # The API returns the actual palette RGB values instead of named colors.
    colors={'text-color':{'rgb(216,57,49)':'red'},
            'background-color':{'rgb(255,245,235)':'light-orange'},
            'border-color':{'rgb(255,186,107)':'orange'}}
    for attr,mapping in colors.items():
        value=node.get(attr)
        if value:
            normalized=re.sub(r'\s+','',value).lower()
            if normalized in mapping: node.set(attr,mapping[normalized])
    # <b><span color>text</span></b> and <span color><b>text</b></span> render identically.
    if node.tag=='b' and len(node)==1 and node[0].tag=='span' and not (node.text or '').strip() and not (node[0].tail or '').strip():
        span=node[0]; inner=ET.Element('b',node.attrib); inner.text=span.text
        inner.extend(list(span)); node=ET.Element('span',span.attrib); node.append(inner)
        value=node.get('text-color')
        if value:
            node.set('text-color',colors['text-color'].get(re.sub(r'\s+','',value).lower(),value))
    if node.tag=='ol' and len(node) and node[0].tag=='li':
        start=node[0].attrib.pop('seq',None)
        if start: node.set('seq',start)
    return node

class ArticleSync:
    def __init__(self,cli,args,article):
        self.cli=cli; self.args=args; self.article=article
        self.date=args.date or self.infer_date()
        if not args.doc_title:
            if not self.date: raise SyncError('未能确定文章所属日期，请提供 --date YYYYMMDD。')
            try: datetime.strptime(self.date,'%Y%m%d')
            except ValueError as exc: raise SyncError('所属日期无效。') from exc
        self.title=args.doc_title or f'兆基日报｜{self.date}｜{article.title}'
        state=Path(args.state_file) if args.state_file else Path(__file__).parent.parent/'.state'/(digest(str(article.source))+'.json')
        self.journal=Journal(state.resolve(),article.source,args.execute)
        self.media_cache=dict(self.journal.data.get('media_sha256',{}))
        self.expected=blocks(parse_xml(article.xml))
        progress=self.journal.data
        resumable=progress.get('stage') in {'created','verified','verification_failed'} or (
            progress.get('stage')=='request_pending' and progress.get('operation') in {'update','rename'})
        recovery_target=progress.get('target') if resumable else ''
        self.target=args.target or article.meta.get('飞书链接') or recovery_target or ''
        self.allow_update=bool(self.target)
        self.created=False; self.changed=False

    def infer_date(self):
        explicit=self.article.meta.get('日期')
        if explicit: return re.sub(r'[^0-9]','',str(explicit))[:8]
        for p in [self.article.source,*self.article.source.parents]:
            m=re.match(r'^(\d{8})(?:｜|$)',p.stem)
            if m: return m[1]
        return None

    def media_sha(self,node):
        if node.get('path'):
            asset=self.article.assets.get(node.get('path'))
            if not asset: raise SyncError('无法定位上传附件：'+node.get('path'))
            return asset['sha256']
        token=node.get('token') or node.get('src') or node.get('file-token') or node.get('file_token')
        if token:
            if token not in self.media_cache:
                rel=Path('readback')/(digest(token)+'.bin'); out=self.cli.cwd/rel
                out.parent.mkdir(exist_ok=True)
                self.cli.run('docs','+media-download','--token',token,'--output','./'+rel.as_posix())
                if not out.is_file(): raise SyncError('附件下载结果不存在：'+str(out))
                self.media_cache[token]=digest(out.read_bytes())
            return self.media_cache[token]
        if node.get('href'): return node.get('href')
        raise SyncError('回读附件缺少可核对的token。')

    def key(self,node,include_width=False):
        node=comparable_node(node)
        tag=node.tag; attrs={}
        keys=['align','text-color','background-color','border-color','emoji','href','lang','seq','done','caption','name']
        if include_width: keys.append('width')
        for key in keys:
            value=node.get(key)
            if value in {None,'','left'} or (key=='seq' and value in {'auto','1'}): continue
            if tag=='img' and key=='name': continue
            attrs[key]=value
        if tag in {'img','source'}:
            attrs['resource']=self.media_sha(node)
            attrs.pop('href',None)
        textual=tag in TEXT_CONTAINERS or (tag in {'li','checkbox','blockquote','callout'} and
                                           any(child.tag in INLINE_TAGS for child in node))
        def text_value(value):
            return value if value and (textual or value.strip()) else ''
        text=text_value(node.text)
        kids=[(self.key(x,include_width),text_value(x.tail)) for x in node]
        return json.dumps([tag,attrs,text,kids],ensure_ascii=False,sort_keys=True)

    def matches(self,actual,expected):
        if self.key(actual)!=self.key(expected): return False
        # Unspecified source sizes accept Feishu's automatic sizing. Explicit
        # widths are checked per occurrence, even when the same image repeats.
        return all(not wanted.get('width') or current.get('width')==wanted.get('width')
                   for current,wanted in zip(actual.iter('img'),expected.iter('img')))

    def fetch(self):
        data=self.cli.run('docs','+fetch','--doc',self.target,'--doc-format','xml','--detail','full')
        document=data.get('document',{})
        if not document.get('content'): raise SyncError('飞书回读没有正文。')
        return document,expand_document(document)

    def children(self,space,parent=None):
        args=['wiki','+node-list','--space-id',str(space),'--page-all','--page-limit','0']
        if parent: args+=['--parent-node-token',parent]
        return self.cli.run(*args).get('nodes',[])

    def locate(self):
        if self.target:
            if '/wiki/' in self.target:
                node=self.cli.run('wiki','+node-get','--node-token',self.target)
                if self.args.parent and node.get('parent_node_token')!=self.args.parent:
                    raise SyncError('已有文章的位置与指定父节点不同，请明确是否需要移动。')
            return
        if self.args.parent:
            parent=self.cli.run('wiki','+node-get','--node-token',self.args.parent)
            space=parent['space_id']; parent=parent['node_token']
        else:
            if not DEFAULT_ROOT: raise SyncError('模板未配置飞书目标；新文章请用--parent指定发布位置。')
            root=self.cli.run('wiki','+node-get','--node-token',DEFAULT_ROOT)
            space=root['space_id']; parent=None
            for title in ['日报｜每日分享','兆基｜操盘手日报',f'{self.date[:4]}年{int(self.date[4:6])}月']:
                item=exact_one(self.children(space,parent),title)
                if not item:
                    if not self.args.execute:
                        return {'status':'would_create_parent','title':title,'document_title':self.title}
                    self.journal.write('request_pending',operation='create_parent',title=title,parent=parent)
                    args=['wiki','+node-create','--title',title,'--obj-type','docx']
                    args+=['--parent-node-token',parent] if parent else ['--space-id',str(space)]
                    item=self.cli.run(*args)
                parent=item.get('node_token')
                if not parent: raise SyncError('父节点没有返回node_token。')
        self.parent=parent; self.space=space
        item=exact_one(self.children(space,parent),self.title)
        if item:
            self.target=item.get('url') or 'https://my.feishu.cn/wiki/'+item['node_token']
            self.allow_update=(self.journal.data.get('target')==self.target or
                (self.journal.data.get('operation')=='create_article' and
                 self.journal.data.get('parent')==parent and self.journal.data.get('title')==self.title))
        elif not self.args.execute:
            return {'status':'would_create','parent_node_token':parent,'document_title':self.title}
        else:
            self.journal.write('request_pending',operation='create_article',parent=parent,title=self.title,digest=self.article.content_digest)
            doc=self.cli.run('docs','+create','--parent-token',parent,'--title',self.title,
                             '--doc-format','xml','--content','-',stdin=self.article.xml).get('document',{})
            self.target=doc.get('url') or doc.get('document_id')
            if not self.target: raise SyncError('创建结果没有返回文档位置。请按目标目录对账。')
            self.created=True
            self.journal.write('created',target=self.target)

    def update(self,document,tree):
        actual=blocks(tree)
        old=[self.key(x) for x in actual]; desired=[self.key(x) for x in self.expected]
        snapshot=[self.key(x,include_width=True) for x in actual]
        changes=[]
        for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(a=old,b=desired,autojunk=False).get_opcodes():
            if tag=='equal':
                for i,j in zip(range(i1,i2),range(j1,j2)):
                    if not self.matches(actual[i],self.expected[j]):
                        changes.append(('replace',i,i+1,j,j+1))
            else: changes.append((tag,i1,i2,j1,j2))
        remote_title=next((''.join(x.itertext()) for x in tree if x.tag=='title'),None)
        rename=remote_title is not None and remote_title!=self.title
        if not self.args.execute:
            return {'status':'would_update' if changes or rename else 'unchanged','target':self.target,'changed_ranges':len(changes),'rename':rename}
        if (changes or rename) and not self.allow_update:
            raise SyncError('已有同名文档但内容不同，请核对后用 --target 指定要更新的文章：'+self.target)
        for tag,i1,i2,j1,j2 in reversed(changes):
            current,now=self.fetch(); rows=blocks(now)
            if [self.key(x,include_width=True) for x in rows[:i2]]!=snapshot[:i2]:
                raise SyncError('飞书正文已发生其他变化，已停止本次写入，请重新核对。')
            args=['docs','+update','--doc',self.target,'--doc-format','xml',
                  '--revision-id',str(current.get('revision_id',-1))]
            payload=''.join(ET.tostring(x,encoding='unicode') for x in self.expected[j1:j2])
            if tag=='insert':
                anchor=block_id(rows[i1-1],end=True) if i1 else '0'
                if not anchor: raise SyncError('回读没有返回插入位置的block ID。')
                args+=['--command','block_insert_after','--block-id',anchor,'--content','-']
            else:
                first=block_id(rows[i1]); last=block_id(rows[i2-1],end=True)
                if not first or not last: raise SyncError('回读没有返回待更新块的ID。')
                args+=['--command','block_delete' if tag=='delete' else 'block_replace']
                args+=['--block-id',first] if first==last else ['--start-block-id',first,'--end-block-id',last]
                if tag!='delete': args+=['--content','-']
            self.journal.write('request_pending',operation='update',target=self.target,digest=self.article.content_digest)
            self.cli.run(*args,stdin=payload if tag!='delete' else None); self.changed=True
        if rename:
            self.journal.write('request_pending',operation='rename',target=self.target,title=self.title)
            args=['drive','+update-title','--title',self.title]
            args+=['--url',self.target] if '://' in self.target else ['--token',self.target,'--type','docx']
            self.cli.run(*args); self.changed=True

    def backfill(self):
        source=self.article.source; raw=source.read_text(); _,body=split_frontmatter(raw)
        if body!=self.article.body: raise SyncError('同步期间本地正文已变化，远端已核对，本地记录尚未回填。')
        values={'类型':'飞书文稿','飞书链接':self.target,
                '同步时间':datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d-%H:%M')}
        m=re.match(r'\A\ufeff?---\r?\n(.*?)\r?\n---(?:\r?\n|$)',raw,re.S)
        header=m[1] if m else '来源文档: []'
        for key,value in values.items():
            line=key+': '+json.dumps(value,ensure_ascii=False)
            if re.search(r'^'+key+r':.*$',header,re.M): header=re.sub(r'^'+key+r':.*$',lambda _:line,header,flags=re.M)
            else: header+=('\n' if header else '')+line
        if not re.search(r'^来源文档:',header,re.M): header+='\n来源文档: []'
        header=re.sub(r'^类型:.*\n?','',header,flags=re.M)
        header='类型: "飞书文稿"\n'+header.strip('\n')
        replacement='---\n'+header+'\n---\n'+body
        with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=source.parent,delete=False) as f:
            f.write(replacement); temp=Path(f.name)
        if source.read_text()!=raw:
            temp.unlink(); raise SyncError('本地文章出现并发修改，未覆盖，请重新回填。')
        temp.replace(source)

    def run(self):
        result=self.locate()
        if result: return result
        document,tree=self.fetch()
        if not self.created:
            result=self.update(document,tree)
            if result: return result
            document,tree=self.fetch()
        actual=blocks(tree)
        if len(actual)!=len(self.expected) or not all(self.matches(a,e) for a,e in zip(actual,self.expected)):
            self.journal.write('verification_failed',target=self.target)
            raise SyncError('回读内容、格式或附件与本地稿不一致，尚未回填。')
        remote_title=next((''.join(x.itertext()) for x in tree if x.tag=='title'),None)
        if remote_title!=self.title: raise SyncError('飞书文档标题回读不符，尚未回填。')
        if hasattr(self,'parent'):
            node=self.cli.run('wiki','+node-get','--node-token',self.target)
            if node.get('parent_node_token')!=self.parent: raise SyncError('回读发现文章父节点不符。')
            self.target=node.get('url') or 'https://my.feishu.cn/wiki/'+node['node_token']
        status='created' if self.created else 'updated' if self.changed else 'unchanged'
        self.journal.write('verified',target=self.target,digest=self.article.content_digest,media_sha256=self.media_cache)
        self.backfill()
        self.journal.write('complete')
        return {'status':status,'local_article':str(self.article.source),'url':self.target,'verification':'xml+attachment-bytes'}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True)
    parser.add_argument('--date',help='文章所属日期 YYYYMMDD')
    parser.add_argument('--target',help='已有飞书文档链接，默认沿用文章YAML')
    parser.add_argument('--parent',help='新文章指定的Wiki父节点')
    parser.add_argument('--doc-title',help='其他栏目已确定的文档标题')
    parser.add_argument('--style',choices=['daily','plain'],default='daily')
    parser.add_argument('--state-file')
    parser.add_argument('--execute',action='store_true')
    args=parser.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix='zhaoji-feishu-') as temp:
            article=Article(args.source,Path(temp),args.style)
            sync=ArticleSync(LarkCli(temp),args,article)
            if args.execute:
                lock=sync.journal.path.with_suffix('.lock'); lock.parent.mkdir(parents=True,exist_ok=True)
                with lock.open('w') as handle:
                    fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
                    result=sync.run()
            else: result=sync.run()
        print(json.dumps({'ok':True,'result':result},ensure_ascii=False,indent=2)); return 0
    except (OSError,ValueError,SyncError,yaml.YAMLError) as exc:
        print(json.dumps({'ok':False,'error':str(exc)},ensure_ascii=False),file=sys.stderr); return 1

if __name__=='__main__': raise SystemExit(main())
