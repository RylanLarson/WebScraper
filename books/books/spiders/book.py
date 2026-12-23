import scrapy

from books.items import BooksItem

RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


class BookSpider(scrapy.Spider):
    name = "book"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com/"]

    def parse(self, response):
        for book in response.css("article.product_pod"):
            # The rating is stored as a class name, e.g. "star-rating Three"
            rating = book.css("p.star-rating::attr(class)").get(default="").split()
            yield BooksItem(
                title=book.css("h3 a::attr(title)").get(),
                price=book.css("p.price_color::text").get(),
                rating=RATINGS.get(rating[-1]) if rating else None,
                availability=book.css("p.availability").xpath("normalize-space()").get(),
                url=response.urljoin(book.css("h3 a::attr(href)").get()),
            )

        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)
