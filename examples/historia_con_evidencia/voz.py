"""Voz provisional gratuita (edge-tts) con el tiempo de cada palabra. Para la voz final graba cada frase en voz/<pieza>_NN.mp3 y corre voz-a-palabras-json."""
import edge_tts,asyncio,json,subprocess,os
G=json.load(open('guiones.json'))
async def f(k,g):
    L=[]
    for n,t in enumerate(g['t']):
        p=f'voz/{k}_{n:02d}.mp3';W=[]
        c=edge_tts.Communicate(t,g['voz'],rate=g['vel'],pitch='-4Hz' if 'Jorge' in g['voz'] else '-2Hz',boundary='WordBoundary')
        with open(p,'wb') as o:
            async for x in c.stream():
                if x['type']=='audio':o.write(x['data'])
                elif x['type']=='WordBoundary':W.append([x['text'],x['offset']/1e7,x['duration']/1e7])
        L.append(dict(t=t,p=p,W=W))
    json.dump(L,open(f'voz/{k}.json','w'),ensure_ascii=False);print(k,len(L),L[0]['W'][:4],L[-1]['W'][-1])
async def m():
    for k,g in G.items():await f(k,g)
asyncio.run(m())
