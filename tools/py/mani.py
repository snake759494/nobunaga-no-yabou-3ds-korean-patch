import hashlib,json,os
def h(p): b=open(p,'rb').read(); return len(b),*(hashlib.new(k,b).hexdigest() for k in('md5','sha1','sha256'))
S=h('Nobunaga no Yabou (Japan).3ds'); O=h('Nobunaga no Yabou (Korean).3ds'); a='NobunagaNoYabou_3DS_KO_v1.0.xdelta'; X=h(a)
M=dict(version='v1.0',date='2026-12-24',game='Nobunaga no Yabou (Japan) / 00040000000FB200 / 3DS (.3ds)',asset=a,asset_size=X[0],asset_sha256=X[3],xdelta_options='xdelta3 -e -0 -S none (no compression)')
for n,v in(('source',S),('output',O)): M.update({n+'_size':v[0],n+'_md5':v[1],n+'_sha1':v[2],n+'_sha256':v[3]})
json.dump(M,open('nobunaga-no-yabou-3ds-korean-patch/release_manifest.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print(M)
