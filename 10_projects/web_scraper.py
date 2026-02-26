#!/usr/bin/env python3
"""
Project: Web Scraper
====================

A comprehensive web scraping tool that demonstrates:
- HTTP requests with urllib and error handling
- HTML parsing and navigation
- Data extraction and cleaning
- Rate limiting and respectful scraping
- Session management and cookies
- Export to various formats
- Concurrent scraping with threading
- Command-line interface
"""

import urllib.request
import urllib.parse
import urllib.error
from urllib.robotparser import RobotFileParser
import html.parser
import re
import json
import csv
import time
import threading
from queue import Queue
from typing import Dict, List, Optional, Any, Union, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import argparse
import sys
from pathlib import Path
import hashlib

# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class ScrapedData:
    """Container for scraped data."""
    url: str
    title: str = ""
    content: str = ""
    links: List[str] = field(default_factory=list)
    images: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = ""
    status_code: int = 0

@dataclass
class ScrapingConfig:
    """Configuration for scraping operations."""
    delay: float = 1.0  # Delay between requests
    timeout: float = 10.0  # Request timeout
    max_retries: int = 3  # Maximum retries per URL
    user_agent: str = "Python Web Scraper 1.0"
    follow_robots: bool = True  # Respect robots.txt
    max_pages: int = 50  # Maximum pages to scrape
    concurrent_workers: int = 1  # Number of concurrent threads

class HTMLParser(html.parser.HTMLParser):
    """Custom HTML parser for extracting data."""

    def __init__(self):
        super().__init__()
        self.reset_parser()

    def reset_parser(self):
        """Reset parser state."""
        self.title = ""
        self.content = []
        self.links = []
        self.images = []
        self.metadata = {}
        self.current_tag = ""
        self.in_title = False
        self.in_content = False

    def handle_starttag(self, tag, attrs):
        """Handle opening tags."""
        self.current_tag = tag
        attrs_dict = dict(attrs)

        if tag == "title":
            self.in_title = True
        elif tag in ["p", "div", "span", "article"]:
            self.in_content = True
        elif tag == "a" and "href" in attrs_dict:
            self.links.append(attrs_dict["href"])
        elif tag == "img" and "src" in attrs_dict:
            self.images.append(attrs_dict["src"])
        elif tag == "meta":
            name = attrs_dict.get("name", "")
            content = attrs_dict.get("content", "")
            if name and content:
                self.metadata[name] = content

    def handle_endtag(self, tag):
        """Handle closing tags."""
        if tag == "title":
            self.in_title = False
        elif tag in ["p", "div", "span", "article"]:
            self.in_content = False
        self.current_tag = ""

    def handle_data(self, data):
        """Handle text data."""
        cleaned_data = data.strip()
        if cleaned_data:
            if self.in_title:
                self.title += cleaned_data
            elif self.in_content:
                self.content.append(cleaned_data)

    def get_results(self) -> Dict[str, Any]:
        """Get parsed results."""
        return {
            "title": self.title.strip(),
            "content": " ".join(self.content),
            "links": self.links,
            "images": self.images,
            "metadata": self.metadata
        }

class WebScraper:
    """Main web scraper class."""

    def __init__(self, config: Optional[ScrapingConfig] = None):
        """Initialize the web scraper."""
        self.config = config or ScrapingConfig()
        self.session_cookies = {}
        self.robots_cache = {}
        self.scraped_urls = set()
        self.failed_urls = []

        # Setup request opener with custom user agent
        self.opener = urllib.request.build_opener()
        self.opener.addheaders = [('User-Agent', self.config.user_agent)]

    # ============================================================================
    # ROBOTS.TXT HANDLING
    # ============================================================================

    def can_fetch(self, url: str) -> bool:
        """Check if URL can be fetched according to robots.txt."""
        if not self.config.follow_robots:
            return True

        try:
            # Parse base URL
            parsed_url = urllib.parse.urlparse(url)
            base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
            robots_url = f"{base_url}/robots.txt"

            # Check cache first
            if base_url not in self.robots_cache:
                rp = RobotFileParser()
                rp.set_url(robots_url)
                try:
                    rp.read()
                    self.robots_cache[base_url] = rp
                except:
                    # If robots.txt cannot be read, assume allowed
                    return True

            return self.robots_cache[base_url].can_fetch(self.config.user_agent, url)

        except Exception as e:
            print(f"Error checking robots.txt: {e}")
            return True

    # ============================================================================
    # HTTP REQUEST HANDLING
    # ============================================================================

    def make_request(self, url: str, retries: int = 0) -> Optional[Tuple[str, int]]:
        """Make HTTP request with error handling and retries."""
        try:
            # Check robots.txt
            if not self.can_fetch(url):
                print(f"❌ Blocked by robots.txt: {url}")
                return None

            # Create request
            request = urllib.request.Request(url)

            # Add cookies if available
            if self.session_cookies:
                cookie_header = "; ".join([f"{k}={v}" for k, v in self.session_cookies.items()])
                request.add_header('Cookie', cookie_header)

            # Make request
            with self.opener.open(request, timeout=self.config.timeout) as response:
                content = response.read().decode('utf-8', errors='ignore')
                status_code = response.getcode()

                # Extract cookies from response
                if hasattr(response, 'headers'):
                    cookie_header = response.headers.get('Set-Cookie')
                    if cookie_header:
                        self._parse_cookies(cookie_header)

                return content, status_code

        except urllib.error.HTTPError as e:
            print(f"❌ HTTP Error {e.code} for {url}")
            if retries < self.config.max_retries:
                time.sleep(2 ** retries)  # Exponential backoff
                return self.make_request(url, retries + 1)
            return None

        except urllib.error.URLError as e:
            print(f"❌ URL Error for {url}: {e}")
            if retries < self.config.max_retries:
                time.sleep(2 ** retries)
                return self.make_request(url, retries + 1)
            return None

        except Exception as e:
            print(f"❌ Unexpected error for {url}: {e}")
            return None

    def _parse_cookies(self, cookie_header: str):
        """Parse cookies from Set-Cookie header."""
        try:
            for cookie in cookie_header.split(','):
                if '=' in cookie:
                    name, value = cookie.split('=', 1)
                    self.session_cookies[name.strip()] = value.split(';')[0].strip()
        except Exception:
            pass

    # ============================================================================
    # URL PROCESSING
    # ============================================================================

    def normalize_url(self, url: str, base_url: str = "") -> str:
        """Normalize and resolve relative URLs."""
        try:
            if base_url:
                return urllib.parse.urljoin(base_url, url)
            return url
        except Exception:
            return url

    def extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        try:
            parsed = urllib.parse.urlparse(url)
            return parsed.netloc
        except Exception:
            return ""

    def is_valid_url(self, url: str) -> bool:
        """Check if URL is valid."""
        try:
            parsed = urllib.parse.urlparse(url)
            return bool(parsed.scheme and parsed.netloc)
        except Exception:
            return False

    # ============================================================================
    # CONTENT EXTRACTION
    # ============================================================================

    def extract_data(self, html_content: str, url: str) -> ScrapedData:
        """Extract data from HTML content."""
        parser = HTMLParser()
        parser.feed(html_content)
        results = parser.get_results()

        # Normalize URLs
        base_url = self.get_base_url(url)
        normalized_links = []
        for link in results["links"]:
            normalized = self.normalize_url(link, base_url)
            if self.is_valid_url(normalized):
                normalized_links.append(normalized)

        normalized_images = []
        for img in results["images"]:
            normalized = self.normalize_url(img, base_url)
            if self.is_valid_url(normalized):
                normalized_images.append(normalized)

        return ScrapedData(
            url=url,
            title=results["title"],
            content=results["content"],
            links=normalized_links,
            images=normalized_images,
            metadata=results["metadata"],
            timestamp=datetime.now().isoformat(),
            status_code=200
        )

    def get_base_url(self, url: str) -> str:
        """Get base URL for resolving relative links."""
        try:
            parsed = urllib.parse.urlparse(url)
            return f"{parsed.scheme}://{parsed.netloc}"
        except Exception:
            return ""

    def extract_text_content(self, html_content: str) -> str:
        """Extract clean text content from HTML."""
        # Remove script and style tags
        html_content = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
        html_content = re.sub(r'<style[^>]*>.*?</style>', '', html_content, flags=re.DOTALL | re.IGNORECASE)

        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', html_content)

        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    # ============================================================================
    # SINGLE URL SCRAPING
    # ============================================================================

    def scrape_url(self, url: str) -> Optional[ScrapedData]:
        """Scrape a single URL."""
        if url in self.scraped_urls:
            print(f"⚠️  Already scraped: {url}")
            return None

        print(f"🌐 Scraping: {url}")

        # Make request
        response = self.make_request(url)
        if not response:
            self.failed_urls.append(url)
            return None

        html_content, status_code = response

        # Extract data
        scraped_data = self.extract_data(html_content, url)
        scraped_data.status_code = status_code

        # Mark as scraped
        self.scraped_urls.add(url)

        # Apply delay
        if self.config.delay > 0:
            time.sleep(self.config.delay)

        return scraped_data

    # ============================================================================
    # BULK SCRAPING
    # ============================================================================

    def scrape_urls(self, urls: List[str]) -> List[ScrapedData]:
        """Scrape multiple URLs."""
        results = []

        for i, url in enumerate(urls):
            if i >= self.config.max_pages:
                print(f"⚠️  Reached maximum pages limit ({self.config.max_pages})")
                break

            scraped_data = self.scrape_url(url)
            if scraped_data:
                results.append(scraped_data)

            # Progress update
            if (i + 1) % 10 == 0:
                print(f"📊 Progress: {i + 1}/{min(len(urls), self.config.max_pages)} URLs processed")

        return results

    def scrape_with_threading(self, urls: List[str]) -> List[ScrapedData]:
        """Scrape URLs using multiple threads."""
        results = []
        results_lock = threading.Lock()
        url_queue = Queue()

        # Add URLs to queue
        for url in urls[:self.config.max_pages]:
            url_queue.put(url)

        def worker():
            """Worker function for threading."""
            while not url_queue.empty():
                try:
                    url = url_queue.get(timeout=1)
                    scraped_data = self.scrape_url(url)
                    if scraped_data:
                        with results_lock:
                            results.append(scraped_data)
                    url_queue.task_done()
                except:
                    break

        # Start worker threads
        threads = []
        for _ in range(self.config.concurrent_workers):
            thread = threading.Thread(target=worker)
            thread.start()
            threads.append(thread)

        # Wait for completion
        for thread in threads:
            thread.join()

        return results

    # ============================================================================
    # CRAWLING (FOLLOWING LINKS)
    # ============================================================================

    def crawl_website(self, start_url: str, max_depth: int = 2, domain_filter: bool = True) -> List[ScrapedData]:
        """Crawl website starting from a URL."""
        results = []
        to_visit = [(start_url, 0)]  # (URL, depth)
        visited = set()
        target_domain = self.extract_domain(start_url) if domain_filter else None

        while to_visit and len(results) < self.config.max_pages:
            url, depth = to_visit.pop(0)

            if url in visited or depth > max_depth:
                continue

            # Filter by domain if requested
            if target_domain and self.extract_domain(url) != target_domain:
                continue

            # Scrape the URL
            scraped_data = self.scrape_url(url)
            if scraped_data:
                results.append(scraped_data)
                visited.add(url)

                # Add links for next level if not at max depth
                if depth < max_depth:
                    for link in scraped_data.links[:10]:  # Limit links per page
                        if link not in visited and link not in [item[0] for item in to_visit]:
                            to_visit.append((link, depth + 1))

            # Progress update
            if len(results) % 5 == 0:
                print(f"📊 Crawled {len(results)} pages, depth {depth}")

        return results

    # ============================================================================
    # SEARCH FUNCTIONALITY
    # ============================================================================

    def search_in_content(self, scraped_data: List[ScrapedData], query: str,
                         search_in: str = "content") -> List[ScrapedData]:
        """Search for query in scraped content."""
        results = []
        query_lower = query.lower()

        for data in scraped_data:
            search_text = ""
            if search_in == "content":
                search_text = data.content.lower()
            elif search_in == "title":
                search_text = data.title.lower()
            elif search_in == "all":
                search_text = f"{data.title} {data.content}".lower()

            if query_lower in search_text:
                results.append(data)

        return results

    def extract_keywords(self, text: str, min_length: int = 4) -> List[Tuple[str, int]]:
        """Extract keywords from text."""
        # Simple keyword extraction
        words = re.findall(r'\b[a-zA-Z]{' + str(min_length) + ',}\b', text.lower())

        # Count frequencies
        word_counts = {}
        for word in words:
            if word not in ['this', 'that', 'with', 'have', 'will', 'from', 'they', 'been']:  # Simple stopwords
                word_counts[word] = word_counts.get(word, 0) + 1

        # Sort by frequency
        return sorted(word_counts.items(), key=lambda x: x[1], reverse=True)

    # ============================================================================
    # DATA EXPORT
    # ============================================================================

    def export_to_csv(self, scraped_data: List[ScrapedData], filename: str):
        """Export scraped data to CSV."""
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['URL', 'Title', 'Content', 'Links Count', 'Images Count', 'Timestamp'])

            for data in scraped_data:
                writer.writerow([
                    data.url,
                    data.title,
                    data.content[:500] + "..." if len(data.content) > 500 else data.content,
                    len(data.links),
                    len(data.images),
                    data.timestamp
                ])

        print(f"✓ Exported {len(scraped_data)} records to {filename}")

    def export_to_json(self, scraped_data: List[ScrapedData], filename: str):
        """Export scraped data to JSON."""
        data_dict = []
        for data in scraped_data:
            data_dict.append({
                'url': data.url,
                'title': data.title,
                'content': data.content,
                'links': data.links,
                'images': data.images,
                'metadata': data.metadata,
                'timestamp': data.timestamp,
                'status_code': data.status_code
            })

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data_dict, f, indent=2, ensure_ascii=False)

        print(f"✓ Exported {len(scraped_data)} records to {filename}")

    def generate_report(self, scraped_data: List[ScrapedData]) -> str:
        """Generate a summary report."""
        if not scraped_data:
            return "No data to report."

        total_pages = len(scraped_data)
        total_links = sum(len(data.links) for data in scraped_data)
        total_images = sum(len(data.images) for data in scraped_data)

        domains = {}
        for data in scraped_data:
            domain = self.extract_domain(data.url)
            domains[domain] = domains.get(domain, 0) + 1

        # Word frequency analysis
        all_content = " ".join(data.content for data in scraped_data)
        keywords = self.extract_keywords(all_content)

        report = []
        report.append("Web Scraping Report")
        report.append("=" * 50)
        report.append(f"Total pages scraped: {total_pages}")
        report.append(f"Total links found: {total_links}")
        report.append(f"Total images found: {total_images}")
        report.append(f"Failed URLs: {len(self.failed_urls)}")

        if domains:
            report.append(f"\nDomains scraped:")
            for domain, count in sorted(domains.items(), key=lambda x: x[1], reverse=True):
                report.append(f"  {domain}: {count} pages")

        if keywords:
            report.append(f"\nTop keywords:")
            for word, count in keywords[:10]:
                report.append(f"  {word}: {count}")

        return "\n".join(report)

# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

def main():
    """Main function with command line interface."""
    parser = argparse.ArgumentParser(description="Web Scraper Tool")
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Common arguments
    def add_common_args(p):
        p.add_argument('--delay', type=float, default=1.0, help='Delay between requests (seconds)')
        p.add_argument('--timeout', type=float, default=10.0, help='Request timeout (seconds)')
        p.add_argument('--max-retries', type=int, default=3, help='Maximum retries per URL')
        p.add_argument('--user-agent', default='Python Web Scraper 1.0', help='User agent string')
        p.add_argument('--no-robots', action='store_true', help='Ignore robots.txt')
        p.add_argument('--max-pages', type=int, default=50, help='Maximum pages to scrape')

    # Scrape command
    scrape_parser = subparsers.add_parser('scrape', help='Scrape single URL')
    scrape_parser.add_argument('url', help='URL to scrape')
    scrape_parser.add_argument('--output', help='Output file (JSON or CSV)')
    add_common_args(scrape_parser)

    # Bulk scrape command
    bulk_parser = subparsers.add_parser('bulk', help='Scrape multiple URLs')
    bulk_parser.add_argument('urls_file', help='File containing URLs (one per line)')
    bulk_parser.add_argument('--output', help='Output file (JSON or CSV)')
    bulk_parser.add_argument('--threads', type=int, default=1, help='Number of concurrent threads')
    add_common_args(bulk_parser)

    # Crawl command
    crawl_parser = subparsers.add_parser('crawl', help='Crawl website')
    crawl_parser.add_argument('start_url', help='Starting URL')
    crawl_parser.add_argument('--depth', type=int, default=2, help='Maximum crawl depth')
    crawl_parser.add_argument('--output', help='Output file (JSON or CSV)')
    crawl_parser.add_argument('--no-domain-filter', action='store_true', help='Allow crawling outside domain')
    add_common_args(crawl_parser)

    # Demo command
    demo_parser = subparsers.add_parser('demo', help='Run demonstration')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Create configuration
    config = ScrapingConfig(
        delay=getattr(args, 'delay', 1.0),
        timeout=getattr(args, 'timeout', 10.0),
        max_retries=getattr(args, 'max_retries', 3),
        user_agent=getattr(args, 'user_agent', 'Python Web Scraper 1.0'),
        follow_robots=not getattr(args, 'no_robots', False),
        max_pages=getattr(args, 'max_pages', 50),
        concurrent_workers=getattr(args, 'threads', 1)
    )

    scraper = WebScraper(config)

    try:
        if args.command == 'demo':
            print("🕷️  Web Scraper Demo")
            print("=" * 50)
            print("This demo shows web scraping capabilities.")
            print("Note: This is for educational purposes only.")
            print("Always respect robots.txt and website terms of service.")
            print()

            # Demo with a simple example
            demo_html = '''
            <html>
            <head>
                <title>Demo Page</title>
                <meta name="description" content="This is a demo page">
            </head>
            <body>
                <h1>Welcome to Demo Page</h1>
                <p>This is sample content for demonstration.</p>
                <a href="/page1">Link 1</a>
                <a href="/page2">Link 2</a>
                <img src="/image1.jpg" alt="Image 1">
            </body>
            </html>
            '''

            # Parse demo HTML
            demo_data = scraper.extract_data(demo_html, "http://example.com/demo")
            print("📄 Parsed Demo HTML:")
            print(f"  Title: {demo_data.title}")
            print(f"  Content: {demo_data.content}")
            print(f"  Links: {demo_data.links}")
            print(f"  Images: {demo_data.images}")
            print(f"  Metadata: {demo_data.metadata}")

            # Show keyword extraction
            keywords = scraper.extract_keywords(demo_data.content)
            print(f"\n🔍 Extracted keywords: {keywords}")

            print("\n" + "=" * 50)
            print("Demo completed!")
            print("Use other commands to scrape real websites.")
            return

        scraped_data = []

        if args.command == 'scrape':
            result = scraper.scrape_url(args.url)
            if result:
                scraped_data = [result]

        elif args.command == 'bulk':
            # Read URLs from file
            urls_file = Path(args.urls_file)
            if not urls_file.exists():
                print(f"❌ URLs file not found: {args.urls_file}")
                return 1

            with open(urls_file, 'r') as f:
                urls = [line.strip() for line in f if line.strip()]

            print(f"📋 Loaded {len(urls)} URLs from {args.urls_file}")

            if config.concurrent_workers > 1:
                scraped_data = scraper.scrape_with_threading(urls)
            else:
                scraped_data = scraper.scrape_urls(urls)

        elif args.command == 'crawl':
            domain_filter = not args.no_domain_filter
            scraped_data = scraper.crawl_website(args.start_url, args.depth, domain_filter)

        # Export results
        if scraped_data and hasattr(args, 'output') and args.output:
            if args.output.endswith('.json'):
                scraper.export_to_json(scraped_data, args.output)
            else:
                scraper.export_to_csv(scraped_data, args.output)

        # Generate report
        report = scraper.generate_report(scraped_data)
        print(f"\n{report}")

    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

if __name__ == "__main__":
    main()