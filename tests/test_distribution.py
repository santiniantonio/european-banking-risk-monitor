"""Negative controls exercise content rules independently of the checksum list."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from verify import ROOT, CORE, STATIC, SOURCES, PINNED, asset, inventory, page, screen, synthetic, target


class Distribution(unittest.TestCase):
    def test_unknown_file(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'notes.md').touch()
            with self.assertRaises(ValueError):
                inventory(root)

    def test_linked_path(self):
        # Model a linked file without requiring permission to create OS links.
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'README.md').touch()
            self.assertEqual(inventory(root),{'README.md'})
            with patch.object(Path,'is_symlink',lambda p:p.name=='README.md'):
                with self.assertRaisesRegex(ValueError,'Linked entry'):
                    inventory(root)

    def test_forbidden_app_payload(self):
        for v in ['model'+'_id','consensus'+'_score','signed'+'_rank','shapley'+'_value',
                  'capital'+'_m','review'+'_private','approval'+'.json']:
            with self.assertRaises(ValueError):
                screen(v,True)

    def test_lab_boundary(self):
        bank='BNP Paribas'
        for v in [bank,'X'*18+'20',next(iter(SOURCES))]:
            with self.assertRaises(ValueError):
                synthetic(v,{bank})
        with self.assertRaises(ValueError):
            target(CORE,'../../data/observations.json')

    def test_exact_urls(self):
        for s in SOURCES:
            screen(s)
            for suffix in ['/foreign','?arg=1','.host']:
                with self.assertRaises(ValueError):
                    screen(s+suffix)

    def test_link_validation(self):
        for link in ['empirical/index.html#other','research/EBRM_Working_Paper.pdf#page=70',
                     '../LICENSE','/index.html','bogus.html','//unlisted','assets/bad.png']:
            with self.assertRaises(ValueError):
                target('docs/index.html',link)

    def test_binary_tamper(self):
        for k in PINNED:
            with self.assertRaises(ValueError):
                asset(k,(ROOT/k).read_bytes()+b'x')

    def test_injected_resource(self):
        k='docs/empirical/index.html'
        s=(ROOT/k).read_text('utf8')
        for insert in ['<script '+'src="'+next(iter(SOURCES))+'"></script>',
                       '<base href="index.html">','<div on'+'load="x">','<img src="./bad">']:
            with self.assertRaises(ValueError):
                page(k,s.replace('</body>',insert+'</body>'))

    def test_policy(self):
        self.assertEqual(len(STATIC),7)
        k='docs/empirical/index.html'
        s=(ROOT/k).read_text('utf8')
        for a,b in [('sha256-','sha1-'),('connect-src','object-src'),
                    ("script-src ","script-src 'unsafe-inline' "),('<style>','<style> ')]:
            self.assertIn(a,s)
            with self.assertRaises(ValueError):
                page(k,s.replace(a,b,1))


class PaperSafety(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import verify
        cls.v=verify
        cls.p=verify.PdfReader(ROOT/'docs/research/EBRM_Working_Paper.pdf',strict=True)

    def test_paper_pages(self):
        for num in (5,12):
            target('docs/index.html','research/EBRM_Working_Paper.pdf#page='+str(num))
        for frag in ['page=2','page=7','page=12&x','page=0','page=5/../x','page=012']:
            with self.assertRaises(ValueError):
                target('docs/index.html','research/EBRM_Working_Paper.pdf#'+frag)

    def test_local_named_links(self):
        for key,num in [('section.2',4),('section.6',11)]:
            for a in [{'/Dest':key},{'/A':{'/S':'/GoTo','/D':key}}]:
                self.assertEqual(self.v.link({'/Subtype':'/Link',**a},self.p),num)
        for key in ['no-such-reference','../book','page.99']:
            with self.assertRaises(ValueError):
                self.v.internal(key,self.p)

    def test_explicit_destinations(self):
        ref=self.p.pages[2].indirect_reference
        self.assertEqual(self.v.internal([ref,'/Fit'],self.p),2)
        for dest in [None,[],[4,'/Fit'],[ref,'/Launch']]:
            with self.assertRaises(ValueError):
                self.v.internal(dest,self.p)

    def test_disallowed_actions(self):
        for name in ['JavaScript','Launch','GoToR','GoToE','SubmitForm','Named','Sound','Movie']:
            with self.assertRaises(ValueError):
                self.v.action({'/S':'/'+name,'/D':'section.2'},self.p)
        for act in [{'/S':'/GoTo','/D':'section.2','/Next':{}},
                    {'/S':'/URI','/URI':next(iter(self.v.PAPER_URLS)),'/Next':{}}]:
            with self.assertRaises(ValueError):
                self.v.action(act,self.p)

    def test_bibliography_urls(self):
        self.assertEqual(len(self.v.PAPER_URLS),8)
        for url in self.v.PAPER_URLS:
            self.assertEqual(self.v.action({'/S':'/URI','/URI':url},self.p),url)
            for bad in [url+'?x',url+'#x',url.lower()+'/doc',url.replace('https','file')]:
                with self.assertRaises(ValueError):
                    self.v.action({'/S':'/URI','/URI':bad},self.p)

    def test_annotation_conflict(self):
        for extra in [{'/AA':{}},{'/A':{}},{'/AP':{}},{'/Subtype':'/Widget'}]:
            with self.assertRaises(ValueError):
                self.v.link({'/Subtype':'/Link','/Dest':'section.2',**extra},self.p)

    def test_nested_catalogue_content(self):
        from pypdf.generic import DictionaryObject,NameObject
        for key in ['/OpenAction','/JavaScript','/EmbeddedFiles','/AcroForm','/AA','/Filespec']:
            fake=DictionaryObject({NameObject(key):DictionaryObject()})
            with patch.object(self.p,'trailer',{'/Root':{'/Names':[fake]}}):
                with self.assertRaisesRegex(ValueError,'foreign'):
                    self.v.inspect_tree(self.p)

    def test_project_links_scoped_to_availability(self):
        page=self.p.pages[15]
        approved=self.v.availability(page,16)
        actual=[]
        for i,pg in enumerate(self.p.pages,1):
            for ref in pg.get('/Annots',[]):
                dest=self.v.link(ref.get_object(),self.p,approved if i==16 else None)
                if dest in self.v.AVAILABILITY:
                    actual.append((i,dest))
        self.assertEqual(actual,[(16,self.v.REPOSITORY),(16,self.v.PORTFOLIO)])
        self.assertTrue(set(self.v.AVAILABILITY).isdisjoint(self.v.PAPER_URLS))
        self.assertNotIn(self.v.REPOSITORY,SOURCES)
        with self.assertRaises(ValueError):
            target('docs/index.html',self.v.REPOSITORY)

    def test_project_wrong_page_or_section(self):
        pg=self.p.pages[15]
        with self.assertRaises(ValueError):
            self.v.availability(pg,18)
        with patch.object(pg,'extract_text',return_value='GitHub repository interactive portfolio'):
            with self.assertRaises(ValueError):
                self.v.availability(pg,16)
        for ref in pg['/Annots']:
            with self.assertRaises(ValueError):
                self.v.link(ref.get_object(),self.p)

    def test_project_annotation_geometry_and_count(self):
        from pypdf.generic import ArrayObject,NameObject
        pg=self.p.pages[15]
        notes=pg['/Annots']
        for values in [notes[:1],list(reversed(notes)),[*notes,notes[0]]]:
            with patch.dict(pg,{NameObject('/Annots'):ArrayObject(values)}):
                with self.assertRaises(ValueError):
                    self.v.availability(pg,16)
        with patch.dict(notes[0].get_object(),{NameObject('/Rect'):notes[1].get_object()['/Rect']}):
            with self.assertRaises(ValueError):
                self.v.availability(pg,16)

    def test_project_action_cannot_be_reused(self):
        pg=self.p.pages[15]
        approved=self.v.availability(pg,16)
        note=pg['/Annots'][0].get_object()
        with self.assertRaises(ValueError):
            self.v.link(dict(note),self.p,approved)
        with self.assertRaises(ValueError):
            self.v.action(dict(note['/A']),self.p,approved)
        with patch.object(self.p,'trailer',{'/Root':{'/A':note['/A']}}):
            with self.assertRaises(ValueError):
                self.v.inspect_tree(self.p,approved)

    def test_project_url_mutations(self):
        from pypdf.generic import NameObject,TextStringObject
        pg=self.p.pages[15]
        for ref in pg['/Annots']:
            act=ref.get_object()['/A']
            url=act['/URI']
            for bad in [url+'#x',url+'?x',url+'other',url.replace('https','file'),
                        url.replace('https','http'),next(iter(self.v.PAPER_URLS))]:
                with patch.dict(act,{NameObject('/URI'):TextStringObject(bad)}):
                    with self.assertRaises(ValueError):
                        self.v.availability(pg,16)
            with patch.dict(act,{NameObject('/Next'):TextStringObject('x')}):
                with self.assertRaises(ValueError):
                    self.v.availability(pg,16)
