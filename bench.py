# bench.py
import argparse
import time
import requests
import re
import sys

# выражение для проверки url вида https://example.com
URL_REGEX = re.compile(
    r'^https://'
    r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
    r'localhost|'
    r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
    r'(?::\d+)?'
    r'(?:/?|[/?]\S+)$', re.IGNORECASE
)

def is_valid_url(url):
    return bool(URL_REGEX.match(url))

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
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('-H', '--hosts', type=str,
                       help='Список хостов через запятую (например: https://ya.ru,https://google.com)')
    group.add_argument('-F', '--file', type=str,
                       help='Путь к файлу со списком URL (по одному на строку)')

    parser.add_argument('-C', '--count', type=int, default=1,
                        help='Количество запросов на каждый хост (целое положительное число)')
    parser.add_argument('-O', '--output', type=str,
                        help='Путь к файлу для сохранения вывода. Если не указан - вывод в консоль.')

    args = parser.parse_args()

    # валидация count
    if args.count < 1:
        print("Ошибка: параметр --count должен быть целым положительным числом.", file=sys.stderr)
        return

    # получение списка хостов
    if args.hosts:
        hosts = [h.strip() for h in args.hosts.split(',') if h.strip()]
    else:
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                hosts = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            print(f"Ошибка: файл '{args.file}' не найден.", file=sys.stderr)
            return
        except Exception as e:
            print(f"Ошибка при чтении файла: {e}", file=sys.stderr)
            return

# валидация url
    invalid_hosts = [host for host in hosts if not is_valid_url(host)]
    if invalid_hosts:
        for host in invalid_hosts:
            print(f"Ошибка: '{host}' не соответствует формату https://example.com", file=sys.stderr)
        return

# выбор вывода
    output_stream = sys.stdout
    if args.output:
        try:
            output_stream = open(args.output, 'w', encoding='utf-8')
        except Exception as e:
            print(f"Ошибка при открытии файла вывода: {e}", file=sys.stderr)
            return

    try:
        for host in hosts:
            times = []
            success = failed = errors = 0

            for _ in range(args.count):
                status, duration = make_request(host)
                if status == 'success':
                    success += 1
                    times.append(duration)
                elif status == 'failed':
                    failed += 1
                    times.append(duration)
                else:
                    errors += 1

            # статистика
            if times:
                min_t = min(times)
                max_t = max(times)
                avg_t = sum(times) / len(times)
            else:
                min_t = max_t = avg_t = 0

            print(f"\nHost:     {host}", file=output_stream)
            print(f"Success:  {success}", file=output_stream)
            print(f"Failed:   {failed}", file=output_stream)
            print(f"Errors:   {errors}", file=output_stream)
            print(f"Min:      {min_t:.2f} ms", file=output_stream)
            print(f"Max:      {max_t:.2f} ms", file=output_stream)
            print(f"Avg:      {avg_t:.2f} ms", file=output_stream)

    finally:
        if args.output and output_stream is not sys.stdout:
            output_stream.close()

if __name__ == '__main__':
    main()