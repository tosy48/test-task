# bench.py
import argparse
import time
import requests
from urllib.parse import urlparse

def is_valid_url(url):
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def make_request(url):
    try:
        start = time.time()
        resp = requests.get(url, timeout=10)
        duration = (time.time() - start) * 1000  # ms

        if 200 <= resp.status_code < 400:
            return 'success', duration
        elif 400 <= resp.status_code < 600:
            return 'failed', duration
        else:
            return 'error', 0
    except requests.RequestException:
        return 'error', 0

def main():
    parser = argparse.ArgumentParser(description="HTTP benchmark tool")
    parser.add_argument('-H', '--hosts', required=True, help='Comma-separated list of hosts (e.g., https://ya.ru)')
    parser.add_argument('-C', '--count', type=int, default=1, help='Number of requests per host (default: 1)')

    args = parser.parse_args()

    hosts = [h.strip() for h in args.hosts.split(',')]
    count = args.count

    # Проверка формата URL
    for host in hosts:
        if not is_valid_url(host):
            print(f"Ошибка: '{host}' не является корректным URL.")
            return

    for host in hosts:
        print(f"\nТестируем хост: {host}")
        times = []
        success = failed = errors = 0

        for _ in range(count):
            status, duration = make_request(host)
            if status == 'success':
                success += 1
                times.append(duration)
            elif status == 'failed':
                failed += 1
                times.append(duration)
            else:
                errors += 1

        # Статистика
        if times:
            min_t = min(times)
            max_t = max(times)
            avg_t = sum(times) / len(times)
        else:
            min_t = max_t = avg_t = 0

        print(f"Host:     {host}")
        print(f"Success:  {success}")
        print(f"Failed:   {failed}")
        print(f"Errors:   {errors}")
        print(f"Min:      {min_t:.2f} ms")
        print(f"Max:      {max_t:.2f} ms")
        print(f"Avg:      {avg_t:.2f} ms")

if __name__ == '__main__':
    main()