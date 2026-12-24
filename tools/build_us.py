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
sub(r'<div class="loc__h loc__hl"[^\n]*?</div>\s*<span class="lang"><button data-lang="en"[^\n]*?</span>\s*','',count=1)
sub(r'<span class="lang region"><a href="/" class="on" title="Colombia · COP">Colombia · COP</a><a href="/us" title="United States · USD">United States · USD</a></span>','<span class="lang region"><a href="/" title="Colombia · COP">Colombia · COP</a><a href="/us" class="on" title="United States · USD">United States · USD</a></span>',count=1)
sub(r"setLang\(q==='es'\|\|q==='en' \? q : \(saved==='es'\|\|saved==='en' \? saved : \(nav\.indexOf\('es'\)===0 \? 'es' : 'en'\)\)\);","setLang('en');")
sub(r'<span>© 2026 ORNITHEA SAS</span>','<span>© 2026 ORNITHEA INC</span>',count=1)
# politica de privacidad propia de ORNITHEA INC
s=s.replace('<label class="consent"><input type="checkbox" id="consent" form="signup" required> <span  data-es="Autorizo a ORNITHEA SAS a tratar mi correo para enviarme noticias de la marca y novedades de sus colecciones, según su &lt;a href=&quot;privacidad.html&quot;&gt;política de tratamiento de datos&lt;/a&gt;. Puedo darme de baja cuando quiera.">I authorise ORNITHEA SAS to process my email to send me brand news and updates on its collections, under its <a href="/privacidad.html">privacy policy</a>. I can unsubscribe at any time.</span></label>','<label class="consent"><input type="checkbox" id="consent" form="signup" required> <span>I agree that ORNITHEA INC may use my email to send me brand news and updates on its collections, as described in its <a href="/us/privacy">privacy policy</a>. I can unsubscribe at any time.</span></label>',1)
s=s.replace('<li><a href="/privacidad.html"><span  data-es="Política de datos">Privacy policy</span></a></li>','<li><a href="/us/privacy">Privacy policy</a></li>',1)
s=s.replace('class="col-card__lnk" href="/prenda/','class="col-card__lnk" href="/us#')
sub(r'<html lang="en"','<html lang="en-US"',count=1)
sub(r'<link rel="canonical" href="https://www.ornitheastyle.com/">','<link rel="canonical" href="https://www.ornitheastyle.com/us">',count=1)
sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="ORNITHEA · Made unhurriedly in Colombia, in the name of the birds. TRINO, our first collection, dedicated to Apolinar\'s Wren. Prices in US dollars.">',count=1)
# 3) precios solo en dolares
sub(r'<span class="col-card__p" data-es="[^"]*">(From )?COP [0-9,]+ · ≈ USD ([0-9]+)</span>',lambda m:'<span class="col-card__p" data-es="%sUSD %s">%sUSD %s</span>'%(m.group(1) or '',m.group(2),m.group(1) or '',m.group(2)))
# 4) barra superior y nota de precios
sub(r'<div class="topbar">.*?</div>','<div class="topbar"><span>TRINO · First collection · <a href="#trino" data-page="home" data-go="trino" style="border-bottom:1px solid currentColor">Discover it</a> · Ships from Colombia to the United States</span></div>',count=1,flags=re.S)
sub(r'(<p class="soon-note col-note" data-es=")[^"]*(">)[^<]*(</p>)',r'\1Prices in US dollars. Ships from Colombia to the United States. 1% of every sale protects the birds that inspire us.\2Prices in US dollars. Ships from Colombia to the United States. 1% of every sale protects the birds that inspire us.\3',count=1)
# 5) compras pendientes: botones desactivados y sin carrito de la tienda en pesos
sub(r'<button type="button" class="col-buy-btn" data-buy="[^"]*"><span data-es="[^"]*">[^<]*</span></button>','<button type="button" class="col-buy-btn" disabled aria-disabled="true"><span data-es="Coming soon">Coming soon</span></button>')
sub(r"try\{cartId=localStorage\.getItem\('ob-cart'\)\}catch\(e\)\{\}","")

# 6) ventana del producto en EE. UU.: sin compra todavia
sub(r'<div class="ob-ov" id="obOv"','<script>window.OB_US=true</script><div class="ob-ov" id="obOv"',count=1)
sub(r'<div class="ob-qrow">','<div class="ob-qrow" style="display:none">',count=1)
sub(r'<button class="ob-add" id="obAdd"><span data-es="[^"]*">[^<]*</span></button>','<button class="ob-add" id="obAdd" disabled><span data-es="Coming soon">Coming soon</span></button>',count=1)
sub(r'<div class="ob-how" id="obHow">.*?</ul></div>','<div class="ob-how" id="obHow"><div class="ob-lb" data-es="How to order">How to order</div><ul><li data-es="Online ordering in US dollars opens soon.">Online ordering in US dollars opens soon.</li><li data-es="x">Want a piece now? <a href="https://wa.me/573169496122" target="_blank" rel="noopener">Message us on WhatsApp</a> and we will help you with your order.</li><li data-es="Every piece ships from Colombia to the United States.">Every piece ships from Colombia to the United States.</li><li data-es="Pre-order pieces are made as a priority and ship in 2 to 4 weeks.">Pre-order pieces are made as a priority and ship in 2 to 4 weeks.</li></ul></div>',count=1,flags=re.S)
os.makedirs(os.path.join(root,'us'),exist_ok=True)
open(os.path.join(root,'us','index.html'),'w',encoding='utf-8').write(s)
print('ok', len(s))
