# Genera /prenda/<handle>.html (una pagina por prenda, con su propio enlace y vista previa para WhatsApp/Instagram/Google)
# a partir de index.html. Correr despues de cualquier cambio en index.html:  python3 tools/build_prendas.py
import re, os, html, json
from PIL import Image
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=open(os.path.join(root,'index.html'),encoding='utf-8').read()
base=src
base=re.sub(r'((?:src|href|poster)=")(coleccion/|media/)',r'\1/\2',base)
base=re.sub(r'(["\'])(media/trino-film)',r'\1/\2',base)
base=re.sub(r'href="(cambios|privacidad)\.html"',r'href="/\1.html"',base)
base=base.replace('&lt;a href=&quot;cambios.html&quot;','&lt;a href=&quot;/cambios.html&quot;').replace('&lt;a href=&quot;privacidad.html&quot;','&lt;a href=&quot;/privacidad.html&quot;')
out=os.path.join(root,'prenda'); os.makedirs(out,exist_ok=True)
ogd=os.path.join(root,'coleccion','og'); os.makedirs(ogd,exist_ok=True)
cards=re.findall(r'<article class="col-card rv" data-handle="([^"]+)"[^>]*>(.*?)</article>',src,re.S)
urls=[]
feed=[]
def strip(t): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',html.unescape(t))).strip()
for h,body in cards:
    name=html.unescape(re.search(r'class="col-card__lnk" href="[^"]+" data-es="([^"]*)"',body).group(1))
    d=re.search(r'class="col-card__d" hidden data-es="([^"]*)"',body); desc=strip(html.unescape(d.group(1))) if d else ''
    short=(desc[:155].rsplit(' ',1)[0]+'…') if len(desc)>158 else desc
    img=re.search(r'<img src="(coleccion/[^"]+)"',body).group(1)
    pr=re.search(r'class="col-card__p" data-es="([^"]*)"',body); price=html.unescape(pr.group(1)) if pr else ''
    num=re.sub(r'[^0-9]','',price.split('·')[0])
    og='coleccion/og/%s.jpg'%h
    im=Image.open(os.path.join(root,img)).convert('RGB'); W,H=im.size
    t=1200/W; im=im.resize((1200,int(H*t)),Image.LANCZOS)
    if im.height>1500: y=int((im.height-1500)*0.3); im=im.crop((0,y,1200,y+1500))
    im.save(os.path.join(root,og),'JPEG',quality=84,optimize=True,progressive=True)
    ow,oh=im.size
    u='https://www.ornitheastyle.com/prenda/'+h
    e=lambda x: html.escape(x,quote=True)
    p=base
    p=re.sub(r'<title>[^<]*</title>','<title>%s · ORNITHEA</title>'%e(name),p,count=1)
    p=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="%s">'%e(short or name),p,count=1)
    p=p.replace('<link rel="canonical" href="https://www.ornitheastyle.com/">','<link rel="canonical" href="%s">'%u,1)
    p=p.replace('<meta property="og:type" content="website">','<meta property="og:type" content="product">',1)
    p=p.replace('<meta property="og:url" content="https://www.ornitheastyle.com/">','<meta property="og:url" content="%s">'%u,1)
    p=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="%s · ORNITHEA">'%e(name),p,count=1)
    p=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="%s">'%e(short or name),p,count=1)
    p=p.replace('<meta property="og:image" content="https://www.ornitheastyle.com/og-image.jpg">','<meta property="og:image" content="https://www.ornitheastyle.com/%s">'%og,1)
    p=re.sub(r'<meta property="og:image:width" content="\d+">','<meta property="og:image:width" content="%d">'%ow,p,count=1)
    p=re.sub(r'<meta property="og:image:height" content="\d+">','<meta property="og:image:height" content="%d">'%oh,p,count=1)
    ld={"@context":"https://schema.org","@type":"Product","name":name,"description":desc or name,"image":"https://www.ornitheastyle.com/"+og,"brand":{"@type":"Brand","name":"ORNITHEA"},"url":u}
    if num:
        ship=0 if float(num)>=350000 else 15000
        ld["offers"]={"@type":"Offer","priceCurrency":"COP","price":num,"url":u,"availability":"https://schema.org/InStock",
            "shippingDetails":{"@type":"OfferShippingDetails",
                "shippingRate":{"@type":"MonetaryAmount","value":ship,"currency":"COP"},
                "shippingDestination":{"@type":"DefinedRegion","addressCountry":"CO"},
                "deliveryTime":{"@type":"ShippingDeliveryTime",
                    "handlingTime":{"@type":"QuantitativeValue","minValue":1,"maxValue":3,"unitCode":"DAY"},
                    "transitTime":{"@type":"QuantitativeValue","minValue":2,"maxValue":5,"unitCode":"DAY"}}},
            "hasMerchantReturnPolicy":{"@type":"MerchantReturnPolicy","applicableCountry":"CO",
                "returnPolicyCategory":"https://schema.org/MerchantReturnFiniteReturnWindow","merchantReturnDays":15,
                "returnMethod":"https://schema.org/ReturnByMail","returnFees":"https://schema.org/ReturnFeesCustomerResponsibility",
                "refundType":"https://schema.org/ExchangeRefund","merchantReturnLink":"https://www.ornitheastyle.com/cambios"}}
    p=p.replace('</head>','<script type="application/ld+json">%s</script>\n</head>'%json.dumps(ld,ensure_ascii=False),1)
    open(os.path.join(out,h+'.html'),'w',encoding='utf-8').write(p)
    cat=re.search(r'data-cat="([^"]+)"',src[src.index('data-handle="%s"'%h):src.index('data-handle="%s"'%h)+300]).group(1)
    cm=re.search(r'<div class="col-card__m"><span data-es="([^"]*)"',body); color=html.unescape(cm.group(1)) if cm else ''
    imgs=['https://www.ornitheastyle.com/'+x for x in re.findall(r'<img[^>]*src="(coleccion/[^"]+)"',body)]
    feed.append(dict(id=h,title=name,desc=desc or name,link=u,img='https://www.ornitheastyle.com/'+og,more=imgs[1:10],price=num,cat=cat,color=color))
    urls.append(u)
sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u in ['https://www.ornitheastyle.com/','https://www.ornitheastyle.com/us','https://www.ornitheastyle.com/pasaporte','https://www.ornitheastyle.com/cambios','https://www.ornitheastyle.com/privacidad']+urls:
    sm+='  <url><loc>%s</loc></url>\n'%u
sm+='</urlset>\n'
open(os.path.join(root,'sitemap.xml'),'w').write(sm)
if not os.path.exists(os.path.join(root,'robots.txt')):
    open(os.path.join(root,'robots.txt'),'w').write('User-agent: *\nAllow: /\nSitemap: https://www.ornitheastyle.com/sitemap.xml\n')
def gcat(h,cat):
    if 'bolsa' in h: return 'Home & Garden > Household Supplies > Laundry Supplies'
    if 'cinturon' in h or 'fajon' in h: return 'Apparel & Accessories > Clothing Accessories > Belts'
    if 'cartera' in h: return 'Apparel & Accessories > Handbags, Wallets & Cases > Handbags'
    return 'Apparel & Accessories > Clothing'
x=html.escape
fx='<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">\n<channel>\n<title>ORNITHEA</title>\n<link>https://www.ornitheastyle.com/</link>\n<description>ORNITHEA · TRINO</description>\n'
for f in feed:
    fx+='<item>\n<g:id>%s</g:id>\n<title>%s</title>\n<description>%s</description>\n<link>%s</link>\n<g:image_link>%s</g:image_link>\n'%(x(f['id']),x(f['title']),x(f['desc']),x(f['link']),x(f['img']))
    for m in f['more']: fx+='<g:additional_image_link>%s</g:additional_image_link>\n'%x(m)
    fx+='<g:price>%s COP</g:price>\n<g:availability>in_stock</g:availability>\n<g:condition>new</g:condition>\n<g:brand>ORNITHEA</g:brand>\n<g:identifier_exists>no</g:identifier_exists>\n<g:google_product_category>%s</g:google_product_category>\n'%(f['price'],x(gcat(f['id'],f['cat'])))
    if f['cat'] in ('mujer','unisex') and 'bolsa' not in f['id']:
        fx+='<g:gender>%s</g:gender>\n<g:age_group>adult</g:age_group>\n'%('female' if f['cat']=='mujer' else 'unisex')
    if f['color'] and 'Mismo color' not in f['color']: fx+='<g:color>%s</g:color>\n'%x(f['color'].replace(' · ','/')[:100])
    fx+='<g:shipping><g:country>CO</g:country><g:price>%s COP</g:price></g:shipping>\n'%('0' if int(f['price'] or 0)>=350000 else '15000')
    fx+='</item>\n'
fx+='</channel>\n</rss>\n'
open(os.path.join(root,'google-feed.xml'),'w',encoding='utf-8').write(fx)
print(len(urls),'prendas')
