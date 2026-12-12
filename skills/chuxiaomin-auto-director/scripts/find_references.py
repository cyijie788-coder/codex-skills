"""只读搜索初晓敏 IP 大脑的两个飞书参考库，保留每条作品的来源。"""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlparse
from urllib.request import Request, urlopen

CLI = str(Path.home() / '.local/bin/lark-cli')
ACCOUNT_UIDS = {'初晓敏': '80134451704', '车若初见': '1283844097186487'}
LIBRARIES = (
    dict(name='车若初见·视频灵感库', base='GIVLbSiYNaHAeIs3Xy0cJvranib', table='tblfssTYcLHz10Sv',
         page='https://ucng8kejg56k.feishu.cn/wiki/Rk6owc404iEM2VkgpBgc6pGpnOh', view='vewjZP486l',
         author='博主', title='作品页标题', links=['视频链接'],
         notes=['素材名称','采集内容','观众痛点','原视频话题','原视频文案摘句','文案拆解','关键画面与时间点']),
    dict(name='陈奕洁爆款选题入库转逐字稿 副本', base='B1y3bOebIap7O6sMh97cXthinLh', table='tbl7JuUkOsgQpJrb',
         page='https://ucng8kejg56k.feishu.cn/base/B1y3bOebIap7O6sMh97cXthinLh', view='vewMnSHQcw',
         author='博主名称', title='标题', links=['作品网址','视频链接'], notes=['标签','直接转逐字稿']),
)
URL = re.compile(r'https?://[^\s\[\]()<>]+')
DOUYIN_PATH = re.compile(r'^/(?:share/)?video/(\d+)(?:/|$)')


def cell(value):
    if isinstance(value,list):
        return '、'.join(str(x) for x in value if x)
    return str(value or '')


def rows(lib):
    fields = [lib['author'],lib['title'],'发布日期',*lib['links'],*lib['notes']]
    projection = [a for f in fields for a in ('--field-id',f)]
    offset = 0
    while True:
        cmd = [CLI,'base','+record-list','--as','user','--base-token',lib['base'],'--table-id',lib['table'],
               '--limit','150','--offset',str(offset),'--format','json',*projection]
        p = subprocess.run(cmd,capture_output=True,text=True,timeout=100)
        if p.returncode:
            raise RuntimeError('飞书读取失败，请检查连接、登录和该表的读取权限')
        block = json.loads(p.stdout)['data']
        if len(block['data'])!=len(block['record_id_list']):
            raise RuntimeError('飞书记录与行号未对齐')
        for rid,values in zip(block['record_id_list'],block['data']):
            yield rid,dict(zip(block['fields'],values))
        if not block.get('has_more'):
            return
        nxt=int(block.get('next_offset') or offset+len(block['data']))
        if nxt<=offset:
            raise RuntimeError('飞书分页未前进')
        offset=nxt


def source_links(values):
    found=set()
    for value in values:
        for url in URL.findall(cell(value)):
            parsed=urlparse(url)
            host=(parsed.hostname or '').lower()
            match=DOUYIN_PATH.match(parsed.path) if host in ('www.douyin.com','www.iesdouyin.com','douyin.com','jingxuan.douyin.com') else None
            if match:
                url='https://www.douyin.com/video/'+match.group(1)
            found.add(url)
    return sorted(found)


def search(lib, terms, start, end):
    candidates=[]
    owners=defaultdict(set)
    for rid,row in rows(lib):
        author=cell(row.get(lib['author'])).strip()
        links=source_links(row.get(f) for f in lib['links'])
        for link in links:
            if author:owners[link].add(author)
        day=cell(row.get('发布日期'))[:10]
        if (start or end) and (not day or start and day<start or end and day>end):
            continue
        title=cell(row.get(lib['title'])) or cell(row.get('素材名称'))
        strengths = [(lib['title'],title,5)]
        strengths.extend((f,cell(row.get(f)),2 if f in ('素材名称','标签','原视频话题') else 1) for f in lib['notes'])
        strengths.extend([('作者字段',author,3),('作品链接',' '.join(links),6)])
        total=0; hits=[]
        for term in terms:
            matched=[(field,content,w) for field,content,w in strengths if term.casefold() in content.casefold()]
            if matched:
                total+=max(w for _,_,w in matched)+2
                hits.extend((field,content,term) for field,content,_ in matched)
        if not hits:continue
        selected=next((h for h in hits if h[0] in lib['notes']),hits[0])
        field,content,term=selected
        pos=content.casefold().find(term.casefold())
        sample=content[max(0,pos-20):pos+len(term)+40]
        url=lib['page']+'?table='+lib['table']+'&view='+lib['view']+'&record='+rid
        candidates.append((total,day,{'素材标题':title,'库内作者':author or None,'日期':day or None,'原片链接':links,
                                      '飞书记录':url,'命中字段':field,'命中片段':sample}))
    candidates.sort(key=lambda row:(row[0],row[1]),reverse=True)
    return candidates,owners


def public_author(url):
    if not url.startswith('https://www.douyin.com/video/'):
        return None
    vid=url.rsplit('/',1)[-1]
    req=Request('https://jingxuan.douyin.com/m/video/'+vid,headers={'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 Version/16.6 Mobile/15E148 Safari/604.1'})
    try:
        with urlopen(req,timeout=10) as resp:html=resp.read().decode()
        raw=html.split('window._SSR_DATA = ',1)[1].split('</script>',1)[0].strip().rstrip(';')
        data=json.loads(raw.replace('undefined','null'))['data']['storeState']['detail']['videoData']['result']
        if str(data['gid']) == vid:
            author = data['media_user']
            return author['screen_name'], str(author.get('id') or '')
    except (OSError,ValueError,KeyError,IndexError,TypeError):
        pass
    return None


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('words',nargs='+',help='车型、场景、关键词或作品链接，可传多个')
    ap.add_argument('--limit',type=int,default=3,choices=range(1,11),metavar='1..10')
    ap.add_argument('--start',type=date.fromisoformat,default=date(2025,8,1))
    ap.add_argument('--end',type=date.fromisoformat,default=date(2026,9,30))
    ap.add_argument('--all-dates',action='store_true')
    args=ap.parse_args()
    if not args.all_dates and args.start>args.end:ap.error('起始日期晚于结束日期')
    start,end=(None,None) if args.all_dates else (args.start.isoformat(),args.end.isoformat())
    terms=list(dict.fromkeys(t.strip() for t in args.words if t.strip()))
    if not terms:ap.error('请提供关键词')
    groups={}; owners=defaultdict(set); incomplete=False
    with ThreadPoolExecutor(max_workers=6) as pool:
        work=[(lib,pool.submit(search,lib,terms,start,end)) for lib in LIBRARIES]
        for lib,job in work:
            try:
                hits,labels=job.result()
                for url,authors in labels.items():owners[url].update(authors)
                groups[lib['name']]={'匹配记录':len(hits),'结果':[x[2] for x in hits[:args.limit]]}
            except (OSError,RuntimeError,ValueError,KeyError,subprocess.TimeoutExpired) as e:
                groups[lib['name']]={'读取异常':str(e),'结果':[]};incomplete=True
        results=[r for g in groups.values() for r in g['结果']]
        urls=sorted({r['原片链接'][0] for r in results if len(r['原片链接'])==1})
        verified=dict(zip(urls,pool.map(public_author,urls)))
    for r in results:
        links=r['原片链接']; label=r['库内作者']
        identity = verified.get(links[0]) if len(links) == 1 else None
        who, uid = identity or (None, None)
        r['原片发布账号']=who
        r['发布账号UID'] = uid or None
        uid_conflict = identity and label in ACCOUNT_UIDS and uid != ACCOUNT_UIDS[label]
        if len(links)!=1 or not label or len(owners[links[0]])>1 or (who and who!=label) or uid_conflict:
            status='归属待核，不能用作该账号的风格证据'
        elif who:status='原片发布账号与库内作者一致'
        else:status='仅有库内标注，原片发布账号待核'
        r['归属核验']=status
    print(json.dumps({'时间范围':[start,end],'参考库':groups},ensure_ascii=False,indent=2))
    return 2 if incomplete else 0


if __name__=='__main__':
    sys.exit(main())
