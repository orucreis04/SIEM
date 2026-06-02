# mini-siem

Python, FastAPI, SQLAlchemy, PostgreSQL ve Docker Compose ile hazırlanmış modüler Mini SIEM MVP projesi.

## Özellikler

- Linux SSH auth log parser
- Apache/Nginx access log parser
- Basit firewall key/value log parser
- Normalize edilmiş `LogEvent` modeli
- `Source` ve `Alert` modelleri
- Risk skoru hesaplama
- Risk eşiğine göre alarm üretme
- Log ingest ve listeleme API endpointleri
- IP bazlı analiz endpointi
- JSON dashboard summary endpointi
- Jinja2 tabanlı basit HTML dashboard

## Kurulum

```bash
cd mini-siem
cp .env.example .env
docker compose up --build
```

API hazır olduğunda:

- Dashboard: <http://localhost:8000/>
- Swagger UI: <http://localhost:8000/docs>
- Health check: <http://localhost:8000/health>

## Örnek Log Ingest

SSH auth log:

```bash
curl -X POST http://localhost:8000/api/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source_name": "linux-ssh-01",
    "source_type": "ssh",
    "raw_log": "Jun  2 10:12:01 siem-host sshd[1122]: Failed password for invalid user admin from 203.0.113.10 port 52212 ssh2"
  }'
```

Web access log:

```bash
curl -X POST http://localhost:8000/api/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source_name": "web-01",
    "source_type": "web",
    "raw_log": "203.0.113.99 - - [02/Jun/2026:10:15:44 +0300] \"GET /.env HTTP/1.1\" 404 121 \"-\" \"curl/8.0\""
  }'
```

Firewall log:

```bash
curl -X POST http://localhost:8000/api/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source_name": "fw-01",
    "source_type": "firewall",
    "raw_log": "Jun  2 10:20:01 fw01 ACTION=DROP SRC=203.0.113.77 DST=10.0.0.15 PROTO=TCP SPT=44444 DPT=22"
  }'
```

Örnekleri toplu göndermek için:

```bash
sh scripts/ingest_samples.sh
```

## API Endpointleri

- `POST /api/ingest`: Log kaydı alır, normalize eder, risk skoru hesaplar ve gerekirse alarm üretir.
- `GET /api/events`: Log event listesini döndürür. `limit`, `offset`, `src_ip`, `event_type` filtrelerini destekler.
- `GET /api/alerts`: Alarm listesini döndürür. `severity`, `status`, `source_ip`, `limit` filtrelerini destekler.
- `GET /api/alerts/{alert_id}`: Tek alarm detayını döndürür.
- `PATCH /api/alerts/{alert_id}/status`: Alarm durumunu günceller.
- `GET /api/alerts/stats/summary`: Alarm özet istatistiklerini döndürür.
- `GET /api/investigation/ip/{ip_address}`: IP bazlı investigation raporu döndürür.
- `GET /api/analytics/ip/{ip_address}`: IP bazlı event ve alarm analizi üretir.
- `GET /api/analytics/summary`: Dashboard özetini JSON olarak döndürür.
- `GET /`: Jinja2 dashboard ekranını gösterir.

## Alarm Endpoint Örnekleri

Alarm listeleme:

```bash
curl "http://localhost:8000/api/alerts?severity=high&status=open&limit=20"
```

Kaynak IP adresine göre alarm listeleme:

```bash
curl "http://localhost:8000/api/alerts?source_ip=203.0.113.10"
```

Alarm detayı:

```bash
curl http://localhost:8000/api/alerts/1
```

Alarm status güncelleme:

```bash
curl -X PATCH http://localhost:8000/api/alerts/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "investigating"}'
```

Geçerli status değerleri: `open`, `investigating`, `closed`, `false_positive`.

Alarm istatistik özeti:

```bash
curl http://localhost:8000/api/alerts/stats/summary
```

Bu endpoint `total_alerts`, `open_alerts`, `investigating_alerts`, `closed_alerts`, `false_positive_alerts`, `critical_alerts` ve `high_alerts` alanlarını döndürür.

IP investigation:

```bash
curl http://localhost:8000/api/investigation/ip/203.0.113.10
```

Bu endpoint IP için `total_events`, `total_alerts`, `open_alerts`, `max_risk_score`, `average_risk_score`, görülme zamanları, dağılımlar, son 50 event ve son 20 alert bilgisini döndürür.

## Proje Yapısı

```text
mini-siem/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── parsers/
│   │   ├── services/
│   │   ├── api/
│   │   ├── utils/
│   │   └── templates/
│   ├── requirements.txt
│   └── Dockerfile
├── sample-logs/
├── scripts/
├── docker-compose.yml
├── .env
└── README.md
```

## Geliştirme Notları

Tablolar uygulama başlangıcında SQLAlchemy ile otomatik oluşturulur. Üretim kullanımında Alembic migration eklenmesi önerilir.
