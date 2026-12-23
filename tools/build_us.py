# Genera /us/index.html (version Estados Unidos, en ingles y en USD) a partir de index.html
import re, os
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=open(os.path.join(root,'index.html'),encoding='utf-8').read()
n=0
def sub(pat,rep,count=0,flags=0):
    global s
    s2,k=re.subn(pat,rep,s,count=count,flags=flags)
    if k==0: raise SystemExit('sin coincidencias: '+pat[:60])
    s=s2; return k
# 1) rutas absolutas (la pagina vive en /us)
sub(r'((?:src|href|poster)=")(coleccion/|media/)',r'\1/\2')
sub(r'(["\'])(media/trino-film)',r'\1/\2')
sub(r'href="(cambios|privacidad)\.html"',r'href="/\1.html"')
# 2) idioma fijo en ingles y selector de pais
sub(r'<span class="lang"><button data-lang="en"[^\n]*?</span>\s*','',count=1)
sub(r'<span class="lang region"><a href="/" class="on" title="Colombia · COP">CO</a><i>/</i><a href="/us" title="United States · USD">US</a></span>','<span class="lang region"><a href="/" title="Colombia · COP">CO</a><i>/</i><a href="/us" class="on" title="United States · USD">US</a></span>',count=1)
sub(r"setLang\(q==='es'\|\|q==='en' \? q : \(saved==='es'\|\|saved==='en' \? saved : \(nav\.indexOf\('es'\)===0 \? 'es' : 'en'\)\)\);","setLang('en');")
sub(r'<html lang="en"','<html lang="en-US"',count=1)
sub(r'<link rel="canonical" href="https://ornitheastyle.com/">','<link rel="canonical" href="https://ornitheastyle.com/us">',count=1)
sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="ORNITHEA · Made unhurriedly in Colombia, in the name of the birds. TRINO, our first collection, dedicated to Apolinar\'s Wren. Prices in US dollars.">',count=1)
# 3) precios solo en dolares
sub(r'<span class="col-card__p" data-es="[^"]*">(From )?COP [0-9,]+ · ≈ USD ([0-9]+)</span>',lambda m:'<span class="col-card__p" data-es="%sUSD %s">%sUSD %s</span>'%(m.group(1) or '',m.group(2),m.group(1) or '',m.group(2)))
# 4) barra superior y nota de precios
sub(r'(Discover it</a>) · Free shipping in Colombia from COP 350,000',r'\1 · Ships from Colombia to the United States')
sub(r'(<p class="soon-note col-note" data-es=")[^"]*(">)[^<]*(</p>)',r'\1Prices in US dollars. Ships from Colombia to the United States. 1% of every sale protects the birds that inspire us.\2Prices in US dollars. Ships from Colombia to the United States. 1% of every sale protects the birds that inspire us.\3',count=1)
# 5) compras pendientes: botones desactivados y sin carrito de la tienda en pesos
sub(r'<button type="button" class="col-buy-btn" data-buy="[^"]*"><span data-es="[^"]*">[^<]*</span></button>','<button type="button" class="col-buy-btn" disabled aria-disabled="true"><span data-es="Coming soon">Coming soon</span></button>')
sub(r"try\{cartId=localStorage\.getItem\('ob-cart'\)\}catch\(e\)\{\}","")
os.makedirs(os.path.join(root,'us'),exist_ok=True)
open(os.path.join(root,'us','index.html'),'w',encoding='utf-8').write(s)
print('ok', len(s))
