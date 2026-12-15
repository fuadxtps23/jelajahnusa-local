# JelajahNusa – Local Cloud Lab

Simulasi lokal untuk latihan LKS Cloud Computing. Semua layanan berjalan di Docker; ini bukan deployment AWS sungguhan.

## Kebutuhan
- Docker Engine
- Docker Compose plugin (`docker compose`)
- Git (opsional)

## Jalankan
```bash
docker compose up -d --build
docker compose ps
```
Buka:
- Website: http://localhost:8080/
- API health: http://localhost:8080/api/health
- API version: http://localhost:8080/api/version
- API bookings: http://localhost:8080/api/bookings

## Analytics
Jalankan ETL, query laporan, dan ringkasan review:
```bash
docker compose --profile tools run --rm analytics
```
Hasil laporan ada di `storage/reports/`.

## Perintah penting
```bash
docker compose logs -f
docker compose logs -f api
docker compose down
```
Reset total database (PERHATIAN: menghapus data database):
```bash
docker compose down -v
```

## Struktur
- `web/`: website PHP 8 + Apache
- `api/`: Node.js 20 API + unit test
- `database/`: skema dan data contoh MySQL
- `analytics/`: Python ETL, SQL analytics, sentiment sederhana
- `data/`: contoh CSV dan JSONL
- `nginx/`: reverse proxy untuk website dan API
- `.github/workflows/`: contoh CI GitHub Actions
- `buildspec.yml`: contoh buildspec CodeBuild untuk dipelajari

## Pemetaan ke PDF LKS
- Modul A: Docker networks, reverse proxy, MySQL, persistent volume, health checks.
- Modul B: data lake lokal berbasis folder, ETL Python, DuckDB SQL, analisis sentimen berbasis aturan.
- Modul C: Docker image, unit test Node, local image build, contoh pipeline CI.

Batasan: Docker Compose tidak menyediakan AWS Multi-AZ, managed RDS, NAT Gateway, CloudFront, IAM, Comprehend, Bedrock, Step Functions, ECS, atau Auto Scaling AWS secara identik. Implementasi lokal ini adalah model pembelajaran.
