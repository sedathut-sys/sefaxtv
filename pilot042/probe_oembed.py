"""Single official oEmbed request per candidate. Metadata is not actual playback or live proof."""
import urllib.request,urllib.parse,urllib.error,json,pathlib
out=pathlib.Path('pilot042-results');out.mkdir(exist_ok=True)
results=[]
for id,expected in [('HvZt-nh9sGg','FRANCE 24 English'),('ROboUHfPUrU','NASA')]:
    query=urllib.parse.urlencode({'url':'https://www.youtube.com/watch?v='+id,'format':'json'})
    r={'id':id,'status':'unknown'}
    try:
        req=urllib.request.Request('https://www.youtube.com/oembed?'+query,headers={'User-Agent':'SefaXTV/0.42 (official embed eligibility check)'})
        with urllib.request.urlopen(req,timeout=10) as response:
            data=json.loads(response.read(100000))
        r.update(author=data.get('author_name'),title=data.get('title'),provider=data.get('provider_name'))
        r['status']='metadata-available' if data.get('author_name')==expected and data.get('provider_name')=='YouTube' and ('/embed/'+id) in data.get('html','') else 'metadata-mismatch'
    except urllib.error.HTTPError as e:r.update(status='http-error',code=e.code)
    except Exception as e:r.update(status='unverified',error=type(e).__name__)
    results.append(r)
(out/'oembed.json').write_text(json.dumps(results,indent=2))
print('OEMBED_RESULT',json.dumps(results),flush=True)
