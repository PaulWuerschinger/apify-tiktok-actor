import urllib.request,urllib.parse,json,time,hashlib,os,re,sys
B='/tmp/claude-0/s/993675189966/scratchpad/dl/'
UA={'User-Agent':'europe-edit/1.0 (one-off video script) python-urllib'}
def get(url,tries=12):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code not in(429,503): raise
            time.sleep(min(60,int(e.headers.get('retry-after') or 5)+1+k))
        except OSError: time.sleep(3+k)
    raise RuntimeError('gave up '+url[:120])
def api(**p):
    p.update(action='query',format='json'); q=urllib.parse.urlencode(sorted(p.items()))
    f=B+'cache/'+hashlib.md5(q.encode()).hexdigest()
    if not os.path.exists(f):
        for k in range(12):
            d=get('https://commons.wikimedia.org/w/api.php?'+q)
            if b'"error"' not in d[:20]: break
            time.sleep(8+4*k)
        else: raise RuntimeError(d[:150])
        open(f,'wb').write(d); time.sleep(2)
    return json.load(open(f))
def search(q,n=8,kind='bitmap'):
    r=api(generator='search',gsrsearch=f'filetype:{kind} {q}',gsrnamespace=6,gsrlimit=n,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=330,iiextmetadatafilter='LicenseShortName|Artist|DateTimeOriginal')
    out=[]
    for p in sorted(r.get('query',{}).get('pages',{}).values(),key=lambda p:p['index']):
        i=p['imageinfo'][0]; m=i.get('extmetadata',{}); g=lambda k:re.sub('<[^>]+>','',str(m.get(k,{}).get('value',''))).strip()[:80]
        out.append(dict(title=p['title'][5:],w=i['width'],h=i['height'],dur=i.get('duration'),mb=i['size']/1e6,url=i['url'],thumb=i.get('thumburl'),lic=g('LicenseShortName'),artist=g('Artist'),date=g('DateTimeOriginal'),page=i['descriptionurl']))
    return out
