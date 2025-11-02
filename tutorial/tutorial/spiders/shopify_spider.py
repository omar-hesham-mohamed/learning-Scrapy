import scrapy
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

class MavinWearSpider(scrapy.Spider):
    name = "products"

    def start_requests(self):
        start_urls = [
            "https://www.mavin-wear.com/collections/men",
            "https://www.mavin-wear.com/collections/women",
        ]

        for url in start_urls:
                yield scrapy.Request(url=url, callback=self.parse)
            
    def parse(self, response):
        # Extract product info
        products = response.css("product-card.product-card, .product-card")

        # stop pagination when no products found
        if not products:
            return

        for product in products:
            href = product.css("a.product-card__link::attr(href), a::attr(href)").get()
            images = product.css("img::attr(src)").getall()
            image_urls = []
            for img in images:
                if img.startswith('//'):
                    image_urls.append(f'https:{img}')
                else:
                    image_urls.append(response.urljoin(img))

            yield {
                "url": response.urljoin(href) if href else None,
                "product_name": product.css(".product-card__title span::text").get(),
                "price": product.css(".money::text").get(),
                "category": "men" if "/collections/men" in response.url else "women",
                "image_urls": image_urls,
            }

        # build next page URL by incrementing ?page=N
        parsed = urlparse(response.url)
        qs = parse_qs(parsed.query)
        current = int(qs.get("page", ["1"])[0])
        next_page = current + 1
        qs["page"] = [str(next_page)]
        next_query = urlencode(qs, doseq=True)
        next_url = urlunparse(parsed._replace(query=next_query))

        yield scrapy.Request(next_url, callback=self.parse, dont_filter=True)

    