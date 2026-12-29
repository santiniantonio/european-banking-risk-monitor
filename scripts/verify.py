"""Verify the closed research package and the smaller Pages surface offline."""
import io
import posixpath
import struct
import zlib
from html.parser import HTMLParser
from xml.etree import ElementTree
from pypdf import PdfReader
import sys
sys.dont_write_bytecode=True
import argparse
import re
import unittest
from pathlib import Path
from compile_pages import DATA, LAB, ROOT, csp, json, products, sha
from contract import encode, manifest, require, validate

sys.path.insert(0,str(LAB/'src'))
import integrity as lab

PAPER_URLS = {
    'https://doi.org/10.1016/0304-4076(85)90158-7',
    'https://eba.europa.eu/sites/default/files/2025-08/5227881b-3a1c-49ee-b988-9478874cb6e5/2025%20EU-wide%20stress%20test%20-%20FAQs%20-%20Results.pdf',
    'https://www.bankingsupervision.europa.eu/activities/srep/2025/html/ssm.srep202511_businessmodelassessmentsrepmethodology.en.html',
    'https://www.bis.org/publ/work369.htm',
    'https://www.eba.europa.eu/eu-wide-stress-test-2025',
    'https://www.eba.europa.eu/risk-and-data-analysis/pillar-3-data-hub',
    'https://www.eba.europa.eu/risk-and-data-analysis/risk-analysis/eu-wide-transparency-exercise',
    'https://www.eba.europa.eu/sites/default/files/2025-01/0246e2f3-fa57-47d1-99f2-7a5b80cae509/2025%20EU-wide%20stress%20test%20-%20Methodological%20Note.pdf',
}

# These are link destinations only inside the paper's availability paragraph.
# Physical page and annotation boxes in PDF points belong to this edition.
REPOSITORY = 'https://github.com/santiniantonio/european-banking-risk-monitor'
PORTFOLIO = 'https://santiniantonio.github.io/european-banking-risk-monitor/'
AVAILABILITY = {
    REPOSITORY: ('GitHub repository', (99.971,430.436,189.737,442.064)),
    PORTFOLIO: ('interactive portfolio', (245.747,415.464,342.043,427.093)),
}

SOURCES = PAPER_URLS | {
    'https://www.eba.europa.eu/risk-and-data-analysis/risk-analysis/eu-wide-transparency-exercise',
    'https://www.eba.europa.eu/eu-wide-stress-test-2025',
    'https://eba.europa.eu/find-out-about-us/legal-notice',
    'https://www.eba.europa.eu/assets/st25/full_database/763451/Metadata_TR.xlsx',
    'https://www.eba.europa.eu/assets/st25/full_database/763451/TRA_CRE_IRB.csv',
    'https://www.eba.europa.eu/assets/st25/full_database/763451/TRA_CRE_STA.csv',
    'https://www.eba.europa.eu/assets/st25/full_database/763451/TRA_OTH.csv',
    'https://www.eba.europa.eu/assets/TE2025/Full_database/883401/tr_cre.csv',
    'https://www.eba.europa.eu/assets/TE2025/Full_database/883401/TR_Metadata.xlsx',
    'https://www.eba.europa.eu/assets/TE2025/Full_database/883401/tr_oth.csv',
    'https://doi.org/10.1016/0304-4076(85)90158-7',
    'https://santiniantonio.github.io/european-banking-risk-monitor/',
    'https://santiniantonio.github.io/european-banking-risk-monitor/assets/preview.png',
    'http://www.w3.org/2000/svg',
}
PINNED = {
    'assets/home.png': 'e423f847fce528ba80925a739ce5bc831b25579f738096d36aac925ad3ab8e99',
    'assets/lab.png': 'e42b62bbef5246b951c1f6ab595b4c7daaa1296e1278ab3229f88071c33d77ed',
    'assets/stress.png': 'b782d37fb0ec9b18e8836a71cb97080702e9bcb2e6044cde83806f8489959593',
    'data/manifest.json': '6e18ef6cbed0582bc7e73118a3b08e39ef9c5c0b1b7aea1dfd3fd417c632f64a',
    'data/observations.json': 'e55dbec9cc425b0586d3d7f0c6c0632c755c975da08ea2f9cbcb5a037bb814e5',
    'data/sources.json': 'c24374948e3add50dfd0bc89903dfadd15d25a2c76bd10d8e46936f6d5c23da1',
    'data/study.json': 'ff3dfd15ca0f3eb08cb81744fdb86e2cf60e66bac6b60f7ecd0b5a8048070728',
    'docs/assets/favicon.svg': '8b70cc8c32dae0ae37b23c559b0ed796477d0bd3b7eec2b8160e0aae8c73f2e5',
    'docs/assets/preview.png': 'e9513acf5555da9315ab301d776fdff3fd2e099e64017f1be21ae220263e7e04',
    'docs/research/EBRM_Working_Paper.pdf': 'fe276964aad5655d6a3adbd59d460a07ed4fdd7bf53a05fb2b90e27ea80f2496',
    'src/brand.svg': 'ff65fda56fdafa761b0cc4fd5a320a498a2f4f9f64a59d7f116e8b73cbb44f72',
}
STATIC = {'docs/index.html','docs/.nojekyll','docs/empirical/index.html',
          'docs/synthetic/index.html','docs/assets/favicon.svg','docs/assets/preview.png',
          'docs/research/EBRM_Working_Paper.pdf'}
CORE = 'synthetic-lab/dashboard/index.html'
EXPECTED = STATIC | {'synthetic-lab/'+path for path in lab.FILES} | {
    '.gitignore','.gitattributes','CHECKSUMS.txt','README.md','NOTICE.md','methods/research.md',
    'LICENSE','CC0-1.0.txt','requirements.txt','data/manifest.json','data/observations.json',
    'data/sources.json','data/study.json','src/home.html','src/home.css','src/frame.html',
    'src/empirical.css','src/empirical.js','src/site.css','src/site.js','src/plots.css',
    'src/plots.js','src/brand.svg','scripts/contract.py','scripts/compile_pages.py',
    'scripts/rebuild_empirical.py','scripts/verify.py','tests/test_public_empirical_release.py',
    'tests/test_sources.py','tests/test_distribution.py','assets/home.png','assets/stress.png',
    'assets/lab.png'}
GENERATED = (STATIC - {p for p in STATIC if p.endswith(('.pdf','.png'))}) | {CORE}


def inventory(root: Path) -> set[str]:
    require(not root.is_symlink() and not root.is_junction(),'Linked root')
    seen=set()
    dirs={p.as_posix() for k in EXPECTED for p in Path(k).parents}
    for path in root.rglob('*'):
        key=path.relative_to(root).as_posix()
        require(not path.is_symlink() and not path.is_junction(),'Linked entry')
        if key.split('/')[0]=='.git':
            continue  # Any future Git metadata needs its own review before publication.
        if path.is_dir() and key in dirs:
            continue
        require(path.is_file() and path.stat().st_nlink==1 and key in EXPECTED,'Unknown entry')
        seen.add(key)
    return seen


def screen(text: str, empirical=False):
    for url in sorted(SOURCES,key=len,reverse=True):
        text=re.sub(re.escape(url)+r"""(?=['"<\s)]|$)""",' ',text)
    forbid = [
        r'(?:https?|wss?|ftp|file)://|(?:src|href)\s*=\s*["\x27]//|www\.',
        r'\b[\w.+-]{1,60}@[\w.-]+\.[a-z]{2,}\b|[a-z]:[\\/]users[\\/]|/(?:home|users|root|tmp)/',
        r'\b(?:password|api[_-]?key|token|secret|authorization)\b[\s"\x27]*[:=]\s*\S+',
        r'\b(?:ghp_|sk-|akia)[a-z0-9_-]{12,}|BEGIN [^ ]* ?PRIVATE KEY',
        r'\b(?:fetch|WebSocket|XMLHttpRequest|sendBeacon|importScripts|eval)\s*\(',
        r'\b(?:srcdoc|onload|onerror)\s*=|@import\s|url\s*\(\s*["\x27]?//',
    ]
    forbid += [
        r'\b(?:phase[_ -]?\d{1,2}|draft[ ]candidate|private[ ]candidate|working paper [aA](?=\s*[|·/]|\.pdf)|dashboard[_]l1|review[_]private|approval\.json)\b',
        r'(?<![A-Z0-9])(?<!\d\.)(?-i:[A-Z0-9]{18}[0-9]{2})(?![A-Z0-9])',
        r'\b(?:javascript|vbscript)\s*:|(?:data):(?:image|application|text)/',
        r'\b(?:onclick|onfocus|onmouseenter|onmouseover|onanimationstart)\s*=',
    ]
    if empirical:
        forbid += [r'\b(?:anomaly_score|consensus_score|ml_flag|ml_rank|model_id|shapley_value|signed_rank|observation_id|'
                   r'st_fraction|te_fraction|reported_fraction|capital_m|trea_m|approval\.json)\b']
    for i,pattern in enumerate(forbid):
        require(not re.search(pattern,text,re.I),'Unexpected content class '+str(i))


def png(raw, size):
    require(raw.startswith(b'\x89PNG\r\n\x1a\n'),'Image signature')
    start=8
    types=[]
    while start<len(raw):
        n,kind=struct.unpack('>I4s',raw[start:start+8])
        block=raw[start+8:start+8+n]
        start+=12+n
        require(zlib.crc32(kind+block)==int.from_bytes(raw[start-4:start],'big'),'PNG CRC')
        require(kind in {b'IHDR',b'IDAT',b'IEND'},'Unexpected metadata or PNG block')
        if kind==b'IHDR':
            require(n==13 and struct.unpack('>II',block[:8])==size,'Image dimensions')
        types.append(kind)
    require(start==len(raw) and types[0]==b'IHDR' and types[-1]==b'IEND'
            and set(types[1:-1])=={b'IDAT'},'Image structure')


def internal(dest,reader):
    """Only locally defined, resolvable named or explicit page destinations."""
    from pypdf.generic import IndirectObject
    if isinstance(dest,str):
        destinations=getattr(reader,'_checked_paper_destinations',None)
        if destinations is None:
            destinations=reader.named_destinations
            reader._checked_paper_destinations=destinations
        require(dest in destinations,'Unknown PDF destination')
        pg=reader.get_destination_page_number(destinations[dest])
    else:
        require(isinstance(dest,list) and len(dest)>=2 and isinstance(dest[0],IndirectObject)
                and dest[1] in {'/XYZ','/Fit','/FitH','/FitV','/FitR','/FitB','/FitBH','/FitBV'},
                'Explicit destination')
        pg=reader.get_page_number(dest[0].get_object())
    require(isinstance(pg,int) and 0<=pg<len(reader.pages),'Unresolved page')
    return pg


def availability(pg,number):
    """Bind the two permitted direct actions to the actual section and link labels."""
    require(number==16, 'Wrong availability page')
    text=pg.extract_text()
    start='Data and code availability'
    end='Author contribution and use of AI'
    require(text.count(start)==text.count(end)==1 and text.index(start)<text.index(end),
            'Missing availability boundaries')
    paragraph=text.split(start)[1].split(end)[0]
    annotations=pg.get('/Annots',[])
    require(len(annotations)==len(AVAILABILITY),'Missing or extra project link')
    approved={}
    for ref, (url,(label,box)) in zip(annotations,AVAILABILITY.items(),strict=True):
        note=ref.get_object()
        dest=note.get('/A')
        require(note.get('/Subtype')=='/Link' and isinstance(dest,dict)
                and dest=={'/Type':'/Action','/S':'/URI','/URI':url}
                and paragraph.count(label)==1 and tuple(map(float,note.get('/Rect',[])))==box,
                'Project link target, label or position')
        approved[id(dest)]=(note,dest,url)
    return approved


def action(a,reader,approved=None):
    require(isinstance(a,dict),'PDF action')
    if a.get('/S')=='/GoTo':
        require(set(a)=={'/S','/D'},'Unexpected GoTo fields')
        return internal(a['/D'],reader)
    require(a.get('/S')=='/URI' and set(a)<= {'/Type','/S','/URI'}
            and isinstance(a.get('/URI'),str),'Forbidden PDF action')
    url=a['/URI']
    if url not in PAPER_URLS:
        permit=(approved or {}).get(id(a))
        require(permit is not None and permit[1] is a and permit[2]==url
                and url in AVAILABILITY,'Unbound project action')
    return url


def link(a,reader,approved=None):
    require(a.get('/Subtype')=='/Link' and not set(a)&{'/AA','/Next','/AP','/FS'}
            and (('/A' in a) != ('/Dest' in a)),'Unexpected annotation')
    if '/Dest' in a:
        return internal(a['/Dest'],reader)
    dest=action(a['/A'],reader,approved)
    if dest in AVAILABILITY:
        require(approved[id(a['/A'])][0] is a,'Unbound project annotation')
    return dest


def inspect_tree(reader,approved=None):
    """Check all objects, including compressed actions and outline entries."""
    from pypdf.generic import IndirectObject, TextStringObject
    disallowed={'/AA','/OpenAction','/JavaScript','/JS','/Launch','/EmbeddedFiles','/EmbeddedFile',
                '/RichMedia','/GoToR','/GoToE','/Filespec','/AcroForm','/XFA','/Metadata','/AF',
                '/Collection','/EF','/Sound','/Movie','/SubmitForm','/ImportData','/XObject',
                '/FileAttachment','/3D','/Rendition','/Named','/Win','/FDecodeParms','/FExternal'}
    def check(v):
        if isinstance(v,IndirectObject):
            return  # the xref walk visits its object once
        if isinstance(v,dict):
            require(not (set(v)&disallowed) and v.get('/Type') not in disallowed
                    and v.get('/Subtype') not in disallowed,'Active or foreign PDF object')
            if '/S' in v and v['/S'] not in ('/D','/r'):
                action(v,reader,approved)
            if '/A' in v:
                uri=action(v['/A'],reader,approved)
                if uri in AVAILABILITY:
                    require(approved[id(v['/A'])][0] is v,'Unexpected project link owner')
            if '/Dest' in v:
                internal(v['/Dest'],reader)
            if '/URI' in v:
                require(v.get('/S')=='/URI','Unexpected URI context')
                action(v,reader,approved)
            if hasattr(v,'get_data'):
                require('/F' not in v,'External stream')
            if v.get('/Type')=='/Annot':
                link(v,reader,approved)
            for key,x in v.items():
                # URI values have already passed the stricter action and owner checks.
                if key!='/URI':
                    check(x)
        elif isinstance(v,list):
            for x in v:
                check(x)
        elif isinstance(v,TextStringObject):
            require(not any(url in v for url in AVAILABILITY),'Project URL outside action')
            screen(str(v),True)
            require(not re.search(r'(?:^[A-Za-z]:[\\/]|^\\\\|^file:)',v,re.I),'Private locator')
    check(reader.trailer)
    for generation,entries in reader.xref.items():
        for number in entries:
            if number:
                check(reader.get_object(IndirectObject(number,generation,reader)))
    for number in reader.xref_objStm:
        check(reader.get_object(IndirectObject(number,0,reader)))


def embedded(font):
    require('/ToUnicode' in font and b'begincmap' in font['/ToUnicode'].get_data(),'Unicode mapping')
    children=font.get('/DescendantFonts',[font])
    require(len(children)>0,'Font descendants')
    for item in children:
        f=item.get_object()
        desc=f['/FontDescriptor']
        require(any(k in desc and len(desc[k].get_data())>0 for k in ('/FontFile','/FontFile2','/FontFile3')),
                'Embedded typeface required')


def pdf(raw):
    require(raw.startswith(b'%PDF-') and raw.rstrip().endswith(b'%%EOF'),'PDF signature')
    reader=PdfReader(io.BytesIO(raw),strict=True)
    require(not reader.is_encrypted and len(reader.pages)==18,'PDF structure')
    meta=reader.metadata
    require(meta.author=='Antonio Gabriele Santini' and meta.title=='European Banking Risk Monitor'
            and meta.subject=='Prudential indicators, peer comparisons and stress scenarios in public EBA disclosures'
            and meta.creator=='LaTeX with hyperref' and meta.get('/CreationDate')==meta.get('/ModDate')=='D:20261229094459Z',
            'Publication identity')
    screen(str(meta),True)
    root=reader.root_object
    require(not reader.attachments and set(root)=={'/Type','/Pages','/Outlines','/Names','/PageMode','/Lang','/PageLabels'}
            and set(root['/Names'])=={'/Dests'} and root['/Lang']=='en','Unexpected catalogue entry')
    require(not re.search(rb'/(?:JavaScript|JS|Launch|EmbeddedFile|RichMedia|GoToR|Filespec)\b',raw),
            'Active PDF content')
    for key in reader.named_destinations:
        internal(key,reader)
    approved=availability(reader.pages[15],16)
    inspect_tree(reader,approved)
    def walk(items):
        for item in items:
            if isinstance(item,list):
                yield from walk(item)
            else:
                screen(item.title,True)
                yield reader.get_destination_page_number(item)+1
    outline=list(walk(reader.outline))
    require(outline==[2,3,4,4,5,5,5,6,6,6,7,7,8,9,10,10,11,12,12,13,14,15,15,15,15,16,16,17,17,17,18],
            'Contents and section order')
    require(reader.page_labels[1:]==['i','ii']+list(map(str,range(1,16))),'Printed pagination')
    found=set()
    for i,pg in enumerate(reader.pages,1):
        t=pg.extract_text()
        require(not any(url in t for url in AVAILABILITY),'Unexpected visible project URL')
        screen(t,True)
        require(len(t)>(200 if i==1 else 850) and '/AA' not in pg and '\ufffd' not in t
                and 595<float(pg.mediabox.width)<596 and 841<float(pg.mediabox.height)<843,'A4 text')
        for n,marker in {1:'Risk Monitor',2:'Contents',5:'J.P. Morgan SE',12:'201.41',13:'HC3',
                         14:'394.196',18:'MacKinnon'}.items():
            if i==n:
                require(marker in t,'Section or page reference changed')
        targets=[link(a.get_object(),reader,approved if i==16 else None)
                 for a in pg.get('/Annots',[])]
        if i==16:
            require(targets==list(AVAILABILITY),'Exact project links')
        if i==2:
            require(targets==[p-1 for p in outline[1:] for _ in range(2)],'Contents links')
        for dest in targets:
            if isinstance(dest,str):
                if dest in AVAILABILITY:
                    require(i==16,'Project link outside availability')
                    continue
                require(i==18,'Only bibliography may open references')
                found.add(dest)
        for ref in pg['/Resources']['/Font'].values():
            embedded(ref.get_object())
    require(found==PAPER_URLS,'Reference URLs')


def asset(k,raw):
    require(k in PINNED and sha(raw)==PINNED[k],'Content pin '+k)
    if k.endswith('.png'):
        png(raw,(1200,630) if k.startswith('docs/') else (1366,920))
    elif k.endswith('.pdf'):
        pdf(raw)
    elif k.endswith('.svg'):
        screen(raw.decode())
        for part in ElementTree.fromstring(raw).iter():
            require(part.tag.split('}')[-1] in {'svg','rect','polygon'} and
                    not any('href' in a or a.startswith('on') for a in part.attrib),'SVG policy')
    else:
        require(k.endswith('.json'),'Unexpected media')


def target(page,link,web=True):
    if link in SOURCES:
        return
    require(not link.startswith(('/','\\')) and not re.search(r'[%:?\\]',link),'Unexpected URI')
    name,_,frag=link.partition('#')
    path=posixpath.normpath(posixpath.join(posixpath.dirname(page),name)) if name else page
    scope={CORE} if web and page==CORE else STATIC if web else EXPECTED
    require(path in scope,'Missing or out-of-scope link '+path)
    if frag:
        allowed={'docs/empirical/index.html':'overview peers stress methods main',
                 'docs/synthetic/index.html':'indicators data peers stress econometrics anomaly methods main',
                 CORE:'indicators data peers stress econometrics anomaly methods main',
                 'docs/research/EBRM_Working_Paper.pdf':'page=5 page=12'}
        require(frag in allowed.get(path,'').split(),'Unknown fragment')


class Page(HTMLParser):
    def __init__(self,key):
        super().__init__()
        self.key=key
        self.policy=[]
        self.ids=set()

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        require(len(a)==len(attrs) and tag not in {'base','embed','iframe','object','form',
                'video','audio','image','img','source','foreignobject','applet','frame'},'Unexpected tag')
        for k in a:
            require(k not in {'src','srcset','srcdoc','data','style','xlink:href','ping','action'}
                    and not k.startswith('on'),'Resource, inline style or event')
        if 'id' in a:
            require(a['id'] not in self.ids,'Duplicate element')
            self.ids.add(a['id'])
        if tag=='meta' and 'http-equiv' in a:
            require(a['http-equiv'].lower()=='content-security-policy','Forbidden HTTP directive')
            self.policy.append(a['content'])
        if tag=='link':
            require(a['rel'] in {'canonical','icon'},'Link relation')
            if a['rel']=='icon':
                require(a['href'] in ('assets/favicon.svg','../assets/favicon.svg') and
                        a['type']=='image/svg+xml','Icon type')
            else:
                require(a['href']=='https://santiniantonio.github.io/european-banking-risk-monitor/','Canonical URL')
        if 'href' in a:
            require(tag in {'link','a'},'Link placement')
            target(self.key,a['href'])


def page(k,s):
    p=Page(k)
    p.feed(s)
    p.close()
    require('main' in p.ids and len(p.policy)==1,'Main or policy absent')
    blocks=[a.strip().split() for a in p.policy[0].split(';') if a.strip()]
    actual={a[0]:a[1:] for a in blocks}
    rules={key:["'none'"] for key in ('default-src','connect-src','form-action','base-uri')}
    if k!=CORE:
        rules['img-src']=["'self'"]
    for tag in ('style','script'):
        items=re.findall('<'+tag+'>(.*?)</'+tag+'>',s,re.S)
        if tag=='script' and k=='docs/index.html':
            require(not items,'Landing script')
            continue
        require(len(items)==1,'Missing or extra script/style')
        rules[tag+'-src']=["'"+csp(items[0])+"'"]
    if k!='docs/index.html':
        rules['object-src']=["'none'"]
    require(len(blocks)==len(actual) and actual==rules,'Unexpected or stale CSP')
    for href in re.findall(r'href="([^"]*)"',s):
        if k=='docs/empirical/index.html' and href=='${sources[id]}':
            continue
        target(k,href)
    if k=='docs/index.html':
        require('property="og:image" content="https://santiniantonio.github.io/european-banking-risk-monitor/assets/preview.png"' in s,'OG image')
    if k!=CORE:
        require(all(v in s for v in ['research/EBRM_Working_Paper.pdf','empirical/index.html',
                                      'synthetic/index.html','assets/favicon.svg']),'Portfolio navigation')
    require(not re.search(r'@import\b|url\s*\(|<\s*(?:iframe|object|embed|form)\b|\ssrc\s*=',s,re.I),'Page injection')


def synthetic(text,names):
    lab.scan(text)
    normal=text.casefold()
    require(not any(name.casefold() in normal for name in names),'Institution in teaching content')


def verify(seen=None):
    require((inventory(ROOT) if seen is None else seen)==EXPECTED,'File catalogue')
    require({k for k in EXPECTED if k.startswith('docs/')}==STATIC,'Pages catalogue')
    checks=''.join(f'{sha((ROOT/k).read_bytes())}  {k}\n' for k in sorted(EXPECTED-{'CHECKSUMS.txt'}))
    require((ROOT/'CHECKSUMS.txt').read_bytes()==checks.encode(),'Digest mismatch')
    lab.verify(LAB)
    data=json.loads(DATA.read_bytes())
    validate(data)
    require(encode(data)+b'\n'==DATA.read_bytes(),'Unexpected serialisation')
    require(manifest(data)==json.loads((ROOT/'data/manifest.json').read_bytes()),'Data manifest')
    names={r[0] for k in ('TE1','DROP') for r in data[k]}
    for k in sorted(EXPECTED):
        raw=(ROOT/k).read_bytes()
        if k in PINNED:
            asset(k,raw)
        if k.endswith(('.pdf','.png')):
            continue
        text=raw.decode()
        if k=='scripts/verify.py':
            # Only this constant declaration needs the repository URL in source code.
            declaration="REPOSITORY = '"+REPOSITORY+"'"
            require(text.count(declaration)==1,'Repository constant')
            text=text.replace(declaration,'REPOSITORY = <checked>')
        screen(text,k.startswith(('docs/empirical','data/','src/')) or k=='docs/index.html')
        if k.startswith('synthetic-lab/') or k=='docs/synthetic/index.html':
            synthetic(text,names)
        if k.endswith('.md'):
            for ref in re.findall(r'\]\(([^)]+)\)',text):
                target(k,ref,False)
        if k in STATIC|{CORE} and k.endswith('.html'):
            page(k,text)
    built=products()
    require(set(built)==GENERATED,'Generated outputs')
    for k,raw in built.items():
        require(raw==(ROOT/k).read_bytes(),'Static output differs')
    emp=built['docs/empirical/index.html'].decode()
    for name,file in [('data',DATA),('study',ROOT/'data/study.json')]:
        raw=file.read_bytes()
        require(f'data-sum="{sha(raw)}">'+raw.decode()+'</script>' in emp and
                f'id="{name}"' in emp,'Embedded data')
    require(all(url in emp for url in SOURCES if url.endswith(('legal-notice',
            'transparency-exercise','test-2025'))),'Attribution')
    return built


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build',action='store_true',help='write back only identical, verified pages')
    args=parser.parse_args()
    pages=verify()
    tests=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
    result=unittest.TextTestRunner(verbosity=2).run(tests)
    if not result.wasSuccessful() or result.skipped or result.testsRun<36:
        raise SystemExit('Incomplete verification')
    if args.build:
        for path,buf in pages.items():
            (ROOT/path).write_bytes(buf)
        verify()
    print(len(EXPECTED),'files, 1474 records, 7 Pages files. Extract and build verified.')
