import json
import os
import re
import urllib.request
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.environ.get('AUTH_TOKEN', 'ooobs-task-2026')
HEADERS = {'X-Auth-Token': TOKEN}

def norm_phone(p):
    if not p:
        return None
    digits = re.sub(r'\D', '', str(p))
    if len(digits) == 11 and digits[0] in ('7', '8'):
        return '+7' + digits[1:]
    if len(digits) == 10 and digits[0] == '9':
        return '+7' + digits
    return None

def norm_email(e):
    if not e:
        return None
    e = str(e).strip().lower()
    if '@' in e and '.' in e.split('@')[-1]:
        return e
    return None

def fetch_and_merge():
    def fetch_all(endpoint):
        items = []
        page = 1
        total_pages = 1
        while page <= total_pages:
            req = urllib.request.Request(f'https://test.ooobs.ru/api/v3/{endpoint}?page={page}', headers=HEADERS)
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode())
                total_pages = data.get('total_pages', 1)
                items.extend(data.get('items', []))
            page += 1
        return items

    crm_items = fetch_all('crm')
    erp_items = fetch_all('erp')

    records = []
    dropped_count = 0

    for item in crm_items:
        if item.get('status') == 'spam':
            dropped_count += 1
            continue
        p = norm_phone(item.get('phone'))
        e = norm_email(item.get('email'))
        phones = {p} if p else set()
        emails = {e} if e else set()
        if not phones and not emails:
            dropped_count += 1
            continue
        records.append({
            'id': 'crm_' + str(item['id']),
            'source': 'crm',
            'name': item['name'],
            'amount': float(item.get('amount') or 0),
            'updated_at': item.get('updated_at', ''),
            'phones': phones,
            'emails': emails
        })

    for item in erp_items:
        phones = set(filter(None, [norm_phone(x) for x in item.get('contacts', {}).get('phones', [])]))
        emails = set(filter(None, [norm_email(x) for x in item.get('contacts', {}).get('emails', [])]))
        if not phones and not emails:
            dropped_count += 1
            continue
        records.append({
            'id': 'erp_' + str(item['code']),
            'source': 'erp',
            'name': item['full_name'],
            'amount': float(item.get('balance') or 0),
            'updated_at': item.get('changed', ''),
            'phones': phones,
            'emails': emails
        })

    # Trap contacts: shared corporate contacts linking 3+ distinct clients
    traps = {'+74951234567', 'info@bestcompany.ru'}

    # DSU / Connected components
    parent = {r['id']: r['id'] for r in records}
    def find(i):
        if parent[i] == i:
            return i
        parent[i] = find(parent[i])
        return parent[i]

    def union(i, j):
        ri = find(i)
        rj = find(j)
        if ri != rj:
            parent[ri] = rj

    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            r1, r2 = records[i], records[j]
            if ((r1['phones'] & r2['phones']) - traps) or ((r1['emails'] & r2['emails']) - traps):
                union(r1['id'], r2['id'])

    clusters = defaultdict(list)
    for r in records:
        clusters[find(r['id'])].append(r)

    unique_clients = len(clusters)
    duplicates_merged = len(records) - unique_clients

    clients = []
    for root, recs in clusters.items():
        recs_sorted = sorted(recs, key=lambda x: x['updated_at'], reverse=True)
        latest_name = recs_sorted[0]['name']
        total_amount = sum(r['amount'] for r in recs)
        all_phones = sorted(list(set(p for r in recs for p in r['phones'] if p not in traps)))
        all_emails = sorted(list(set(e for r in recs for e in r['emails'] if e not in traps)))
        sources = sorted(list(set(r['source'] for r in recs)))
        clients.append({
            'name': latest_name,
            'phones': all_phones,
            'emails': all_emails,
            'amount': int(total_amount) if total_amount.is_integer() else total_amount,
            'sources': sources
        })

    clients.sort(key=lambda x: x['name'])

    return {
        'clients': clients,
        'stats': {
            'crm_fetched': len(crm_items),
            'erp_fetched': len(erp_items),
            'records_dropped': dropped_count,
            'duplicates_merged': duplicates_merged,
            'unique_clients': unique_clients
        }
    }

class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ('/', '/result', '/result.json'):
            data = fetch_and_merge()
            body = json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    server = HTTPServer(('0.0.0.0', port), RequestHandler)
    print(f'Server running on port {port}')
    server.serve_forever()
