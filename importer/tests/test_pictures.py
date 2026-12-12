import io
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, TestCase

from catalog.models import Category, Offer, Product
from demo_data.build_demo_data import PRODUCTS
from demo_data.product_icons import icon_name, picture_url
from importer.normalizer import MAX_PICTURE_LEN, normalize_offer
from importer.yml_parser import iter_offers

from .helpers import CATEGORY_MAP, do_import, feed_xml, make_shop, offer_xml, raw

PICTURE = "http://127.0.0.1:8000/static/demo_images/smartphones-samsung-galaxy-s24-8-256gb.svg"
IMAGES_DIR = Path(settings.BASE_DIR) / "static" / "demo_images"


def norm(**fields):
    return normalize_offer(raw(**fields), CATEGORY_MAP)


class PictureParsingTests(SimpleTestCase):
    def test_parser_reads_picture(self):
        [offer] = iter_offers(io.BytesIO(feed_xml(offer_xml("1", picture=PICTURE))))
        self.assertEqual(offer.picture, PICTURE)

    def test_missing_picture_is_empty(self):
        [offer] = iter_offers(io.BytesIO(feed_xml(offer_xml("1"))))
        self.assertEqual(offer.picture, "")

    def test_valid_picture_is_kept(self):
        self.assertEqual(norm(picture=PICTURE).picture, PICTURE)

    def test_bad_pictures_are_dropped_without_rejecting_the_offer(self):
        for bad in ("", "/static/a.svg", "javascript:alert(1)", "ftp://host/a.svg", "http://", "x" * (MAX_PICTURE_LEN + 1)):
            with self.subTest(picture=bad[:30]):
                self.assertEqual(norm(picture=bad).picture, "")

    def test_picture_does_not_change_content_hash(self):
        self.assertEqual(norm(picture=PICTURE).content_hash(), norm(picture="").content_hash())


class PictureImportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.smartphones = Category.objects.create(name="Смартфоны", slug="smartphones")

    def setUp(self):
        self.shop = make_shop("Первый")

    def feed(self, picture=PICTURE, offer_id="1"):
        return feed_xml(offer_xml(offer_id, picture=picture))

    def test_import_fills_empty_product_image(self):
        do_import(self.shop, self.feed())
        self.assertEqual(Product.objects.get().image_url, PICTURE)

    def test_existing_image_is_not_overwritten(self):
        do_import(self.shop, self.feed())
        Product.objects.update(image_url="http://example.com/own.jpg")
        do_import(self.shop, self.feed("http://example.com/other.jpg"))
        self.assertEqual(Product.objects.get().image_url, "http://example.com/own.jpg")

    def test_image_is_added_to_an_already_imported_product(self):
        do_import(self.shop, self.feed(picture=None))
        self.assertEqual(Product.objects.get().image_url, "")
        do_import(self.shop, self.feed())
        self.assertEqual(Product.objects.get().image_url, PICTURE)

    def test_offer_is_not_updated_only_because_of_picture(self):
        do_import(self.shop, self.feed(picture=None))
        run = do_import(self.shop, self.feed())
        self.assertEqual((run.stats["updated"], run.stats["unchanged"]), (0, 1))

    def test_one_product_in_two_shops_gets_one_image(self):
        other = make_shop("Второй")
        do_import(self.shop, self.feed())
        do_import(other, self.feed())
        self.assertEqual(Product.objects.count(), 1)
        self.assertEqual(Offer.objects.count(), 2)
        self.assertEqual(Product.objects.get().image_url, PICTURE)

    def test_offer_without_picture_leaves_image_empty(self):
        do_import(self.shop, self.feed(picture=None))
        self.assertEqual(Product.objects.get().image_url, "")


class DemoIconsTests(SimpleTestCase):
    def test_every_product_has_its_own_svg_icon(self):
        names = [icon_name(product) for product in PRODUCTS]
        self.assertEqual(len(names), len(set(names)))
        for name in names:
            with self.subTest(icon=name):
                text = (IMAGES_DIR / f"{name}.svg").read_text(encoding="utf-8")
                self.assertTrue(text.startswith("<svg"))

    def test_no_unused_icon_files(self):
        self.assertEqual({path.stem for path in IMAGES_DIR.glob("*.svg")}, {icon_name(p) for p in PRODUCTS})

    def test_every_demo_feed_offer_has_a_picture_of_an_existing_icon(self):
        for feed_file in sorted(settings.DEMO_FEEDS_DIR.glob("*.yml")):
            with open(feed_file, "rb") as feed:
                offers = [offer for offer in iter_offers(feed) if "-ERR-" not in offer.id]
            with self.subTest(feed=feed_file.name):
                self.assertTrue(offers)
                for offer in offers:
                    self.assertTrue(offer.picture.startswith("http"), offer.id)
                    self.assertTrue((IMAGES_DIR / offer.picture.rsplit("/", 1)[-1]).is_file(), offer.id)

    def test_picture_url_matches_file_name(self):
        self.assertEqual(picture_url(PRODUCTS[0]).rsplit("/", 1)[-1], icon_name(PRODUCTS[0]) + ".svg")
