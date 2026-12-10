# pip install requests
import argparse
import os
import sys

import requests


def send_request(search, search_type="video", sort_by="upload_date", output="output.txt"):
    response = requests.get(
        url="https://app.scrapingbee.com/api/v1/youtube/search",
        headers={"Authorization": f"Bearer {os.environ['SCRAPINGBEE_API_KEY']}"},
        params={
            "search": search,
            "type": search_type,
            "sort_by": sort_by,
        },
        timeout=60,
    )
    print("Response HTTP Status Code:", response.status_code)

    if not response.ok:
        print("Request failed:", response.text[:500], file=sys.stderr)
        return

    with open(output, "a", encoding="utf-8") as f:
        f.write(response.content.decode("utf-8"))
        f.write("\n")
    print(f"Appended results for {search!r} to {output}")


def main():
    parser = argparse.ArgumentParser(description="Search YouTube via ScrapingBee.")
    parser.add_argument("search", nargs="+", help="search terms (quotes optional)")
    parser.add_argument("--type", default="video", help="result type (default: video)")
    parser.add_argument("--sort-by", default="upload_date", help="sort order (default: upload_date)")
    parser.add_argument("--output", default="output.txt", help="file to append results to")
    args = parser.parse_args()

    if "SCRAPINGBEE_API_KEY" not in os.environ:
        sys.exit("Set the SCRAPINGBEE_API_KEY environment variable first.")

    send_request(" ".join(args.search), args.type, args.sort_by, args.output)


if __name__ == "__main__":
    main()