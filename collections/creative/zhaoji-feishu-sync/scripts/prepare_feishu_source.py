#!/usr/bin/env python3
"""Convert a finished local Markdown article to Feishu XML, preserving its text."""
from __future__ import annotations
import argparse, hashlib, html, json, re, shutil, subprocess, sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import urlopen
import yaml

class SyncError(RuntimeError):
    pass

def digest(value):
    return hashlib.sha256(value.encode() if isinstance(value,str) else value).hexdigest()

def split_frontmatter(text):
    match=re.match(r'\A\ufeff?---\r?\n(.*?)\r?\n---(?:\r?\n|$)',text,re.S)
    if not match: return {},text
    data=yaml.safe_load(match[1]) or {}
    if not isinstance(data,dict): raise SyncError('文章YAML需要是字段列表。')
    return data,text[match.end():]

def tokens(source):
    p=subprocess.run(['node',str(Path(__file__).with_name('markdown_tokens.mjs'))],input=source,text=True,capture_output=True)
    if p.returncode: raise SyncError('Markdown解析失败：'+p.stderr[-500:])
    return json.loads(p.stdout)

def parse_xml(content):
    try: return ET.fromstring('<document>'+re.sub(r'<\?xml[^>]*>','',content)+'</document>')
    except ET.ParseError as exc: raise SyncError('XML无法解析：'+str(exc)) from exc

def is_local_note_link(target):
    link=urlparse(target)
    if link.scheme.lower()=='obsidian': return True
    if link.scheme.lower() not in {'','file'} or (not link.scheme and link.netloc): return False
    return Path(unquote(link.path)).suffix.lower()=='.md'

def published_tokens(items):
    local_depth=None
    for item in items:
        if item['type']=='heading':
            depth=item['depth']
            if local_depth is not None and depth<=local_depth: local_depth=None
            if local_depth is None and item['text'].strip().rstrip('：:') in {'本地关联','本地关联信息'}:
                local_depth=depth
        if local_depth is None: yield item

def exclude_local_references(node):
    # Code examples remain article content. Only the generated upload tree changes.
    if node.tag in {'code','pre'}: return False
    clean=lambda value:re.sub(r'!?\[\[[^\]]+\]\]','',value) if value else value
    old=node.text; node.text=clean(old); changed=node.text!=old
    previous=None
    containers={'p','span','b','em','del','li','ul','ol','blockquote','callout','div','section','h1','h2','h3','h4','h5','h6'}
    for child in list(node):
        old=child.tail; child.tail=clean(old); changed|=child.tail!=old
        local=child.tag=='local-reference' or (child.tag=='a' and is_local_note_link(child.get('href','')))
        child_changed=False if local else exclude_local_references(child)
        empty=not ''.join(child.itertext()).strip() and not any(x.tag in {'img','source','br','hr','code','pre','table'} for x in child.iter())
        escaped=child.tag=='escaped-text'
        if local or escaped or (child_changed and child.tag in containers and empty):
            tail=(''.join(child.itertext()) if escaped else '')+(child.tail or '')
            if previous is None: node.text=(node.text or '')+tail
            else: previous.tail=(previous.tail or '')+tail
            node.remove(child); changed=True
        else:
            previous=child; changed|=child_changed
    return changed

def validate_callouts(tree):
    allowed={'p','ul','ol','li','checkbox','span','b','em','u','del','a','br','code','latex','cite'}
    for box in tree.iter('callout'):
        for child in box.iter():
            if child is not box and child.tag not in allowed:
                raise SyncError('高亮提示框内暂不支持此内容（'+child.tag+'）；请先确定可用的排版，原文未改动。')

class Article:
    def __init__(self,source,stage,style='daily'):
        self.source=Path(source).resolve(); self.stage=Path(stage); self.style=style
        self.raw=self.source.read_text(encoding='utf-8')
        self.meta,self.body=split_frontmatter(self.raw)
        self.assets={}
        self.remote_assets={}
        self.vault=next((p for p in self.source.parents if (p/'AGENTS.md').is_file()),self.source.parent)
        tree=parse_xml(self.render(published_tokens(tokens(self.body))))
        exclude_local_references(tree)
        if not len(tree) or tree[0].tag!='h1': raise SyncError('文章正文需要自己的一级首标题，请先确定标题。')
        validate_callouts(tree)
        if style=='daily':
            tree[0].set('align','center')
            for box in tree.iter('callout'):
                box.set('background-color','light-orange'); box.set('border-color','orange')
        for item in tree.iter():
            if item.tag=='img' and item.get('href'):
                asset=self.remote_asset(item.attrib.pop('href'))
                item.set('path',asset['upload'])
            if item.tag in {'img','source'} and 'path' in item.attrib:
                item.set('path',self.asset(item.get('path'))['upload'])
        self.title=''.join(tree[0].itertext()).strip()
        self.xml=''.join(ET.tostring(x,encoding='unicode') for x in tree)
        self.body_digest=digest(self.body)
        self.content_digest=digest(self.xml+json.dumps({k:v['sha256'] for k,v in self.assets.items()},sort_keys=True))

    @staticmethod
    def quote(value): return '"'+html.escape(str(value),quote=True)+'"'

    def asset_path(self,target,required=True):
        target=unquote(target).removeprefix('@').split('#',1)[0]
        if urlparse(target).scheme.lower()=='file': target=urlparse(target).path
        relative=Path(target)
        candidates=[relative] if relative.is_absolute() else [self.source.parent/relative,self.vault/relative]
        found=list(dict.fromkeys(p.resolve() for p in candidates if p.is_file()))
        if not found and '/' not in target: found=[p for p in self.vault.rglob(target) if p.is_file()]
        if len(found)!=1:
            if required or found: raise SyncError(f'附件需要唯一定位：{target}（找到{len(found)}份）')
            return None
        return found[0]

    def asset(self,target):
        for old in self.assets.values():
            if unquote(target).removeprefix('@').split('#',1)[0]==old['upload'].removeprefix('@'): return old
        p=self.asset_path(target); sha=digest(p.read_bytes()); rel=Path('assets')/sha[:16]/p.name
        destination=self.stage/rel; destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,destination)
        key='@./'+rel.as_posix()
        result={'path':str(p),'upload':key,'sha256':sha,'name':p.name}
        self.assets[key]=result
        return result

    def remote_asset(self,target):
        if target in self.remote_assets: return self.remote_assets[target]
        url='https:'+target if target.startswith('//') else target
        if urlparse(url).scheme.lower() not in {'http','https'}:
            raise SyncError('网络图片需要HTTP或HTTPS链接。')
        limit=20*1024*1024
        try:
            with urlopen(url,timeout=30) as response: data=response.read(limit+1)
        except (OSError,ValueError) as exc:
            raise SyncError('网络图片下载失败：'+str(exc)) from exc
        if len(data)>limit: raise SyncError('网络图片超过飞书支持的20MiB大小。')
        if data.startswith(b'\x89PNG\r\n\x1a\n'): extension='.png'
        elif data.startswith(b'\xff\xd8\xff'): extension='.jpg'
        elif data[:6] in {b'GIF87a',b'GIF89a'}: extension='.gif'
        elif data[:4]==b'RIFF' and data[8:12]==b'WEBP': extension='.webp'
        else: raise SyncError('网络链接未返回支持的PNG、JPEG、GIF或WebP图片。')
        sha=digest(data); name='image'+extension; rel=Path('assets')/sha[:16]/name
        destination=self.stage/rel; destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes(data)
        key='@./'+rel.as_posix()
        result={'path':str(destination),'upload':key,'sha256':sha,'name':name,'url':target}
        self.assets[key]=result; self.remote_assets[target]=result
        return result

    def media(self,target,label,image,width=''):
        link=urlparse(target)
        if link.scheme in {'http','https'} or (not link.scheme and link.netloc):
            return ('<img href='+self.quote(target)+' caption='+self.quote(label)+'/>' if image else
                    '<a href='+self.quote(target)+'>'+html.escape(label)+'</a>')
        asset=self.asset(target)
        tag='img' if image and Path(asset['name']).suffix.lower() in {'.png','.jpg','.jpeg','.gif','.webp'} else 'source'
        attrs=' path='+self.quote(asset['upload'])
        if tag=='img':
            attrs+=' caption='+self.quote(label)
            if width.isdigit(): attrs+=' width='+self.quote(width)
        else: attrs+=' name='+self.quote(label or asset['name'])
        return '<'+tag+attrs+'/>'

    def text(self,value):
        result=[]; cursor=0
        for m in re.finditer(r'(!?)\[\[([^\]]+)\]\]',value):
            result.append(html.escape(value[cursor:m.start()]))
            parts=m[2].split('|',1); target=parts[0]
            label=parts[1] if len(parts)>1 else target.split('/')[-1].split('#')[0]
            ext=Path(target.split('#')[0]).suffix.lower()
            attachment=bool(ext and ext!='.md' and (m[1] or self.asset_path(target,required=False)))
            result.append(self.media(target,'' if label.isdigit() else label,bool(m[1]),label if label.isdigit() else '')
                          if attachment else '<local-reference/>')
            cursor=m.end()
        result.append(html.escape(value[cursor:])); return ''.join(result)

    def render(self,items): return ''.join(self.one(t) for t in items)

    def one(self,t):
        kind=t['type']; content=lambda:self.render(t.get('tokens',[]))
        if kind=='space': return ''
        if kind=='text': return content() if 'tokens' in t else self.text(t['text'])
        if kind=='escape': return '<escaped-text>'+html.escape(t['text'])+'</escaped-text>'
        if kind=='paragraph': return '<p>'+content()+'</p>'
        if kind=='heading': return f'<h{t["depth"]}>'+content()+f'</h{t["depth"]}>'
        if kind=='strong':
            value='<b>'+content()+'</b>'
            return '<span text-color="red">'+value+'</span>' if self.style=='daily' else value
        if kind in {'em','del'}: return '<'+kind+'>'+content()+'</'+kind+'>'
        if kind=='br': return '<br/>'
        if kind=='hr': return '<hr/>'
        if kind=='codespan': return '<code>'+html.escape(t['text'])+'</code>'
        if kind=='code': return '<pre lang='+self.quote(t.get('lang','').split(' ')[0])+'><code>'+html.escape(t['text'])+'</code></pre>'
        if kind=='html': return t['text']
        if kind=='link':
            href=html.unescape(t['href']); link=urlparse(href)
            if is_local_note_link(href): return '<local-reference/>'
            label=content()
            if href.startswith('#'): return label
            if link.scheme.lower()=='file' or (not link.scheme and not link.netloc): return self.media(href,html.unescape(re.sub('<[^>]+>','',label)),False)
            return '<a href='+self.quote(href)+'>'+label+'</a>'
        if kind=='image': return self.media(html.unescape(t['href']),t.get('text',''),True)
        if kind=='list':
            tag='ol' if t.get('ordered') else 'ul'
            seq=' seq='+self.quote(t.get('start',1)) if tag=='ol' else ''
            return '<'+tag+seq+'>'+self.render(t['items'])+'</'+tag+'>'
        if kind=='list_item':
            inner=content()
            if t.get('task'): inner='<checkbox done='+self.quote(str(bool(t.get('checked'))).lower())+'>'+inner+'</checkbox>'
            return '<li>'+inner+'</li>'
        if kind=='blockquote':
            if t.get('callout'):
                box=t['callout']; icons={'note':'📝','info':'ℹ️','tip':'💡','warning':'⚠️','important':'📌','question':'❓'}
                title=box['title']; emoji=icons.get(box['kind'],'📌')
                symbol=re.match(r'([^\w\s\u4e00-\u9fff]+)\s*',title)
                if symbol: emoji=symbol[1]; title=title[symbol.end():]
                heading='<p>'+self.text(title)+'</p>' if title else ''
                return '<callout emoji='+self.quote(emoji)+'>'+heading+content()+'</callout>'
            return '<blockquote>'+content()+'</blockquote>'
        if kind=='table':
            def row(cells,tag): return '<tr>'+''.join('<'+tag+'><p>'+self.render(c['tokens'])+'</p></'+tag+'>' for c in cells)+'</tr>'
            return '<table><thead>'+row(t['header'],'th')+'</thead><tbody>'+''.join(row(r,'td') for r in t['rows'])+'</tbody></table>'
        raise SyncError('暂不能完整转换的Markdown内容：'+kind)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True)
    parser.add_argument('--output-dir',required=True)
    parser.add_argument('--style',choices=['daily','plain'],default='daily')
    args=parser.parse_args(); stage=Path(args.output_dir).resolve(); stage.mkdir(parents=True,exist_ok=True)
    try:
        article=Article(args.source,stage,args.style); (stage/'article.xml').write_text(article.xml)
        info={'title':article.title,'body_sha256':article.body_digest,'assets':list(article.assets.values())}
        (stage/'manifest.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps({'ok':True,'output':str(stage/'article.xml'),**info},ensure_ascii=False))
    except (OSError,SyncError,yaml.YAMLError) as exc:
        print(json.dumps({'ok':False,'error':str(exc)},ensure_ascii=False),file=sys.stderr); return 1
    return 0

if __name__=='__main__': raise SystemExit(main())
