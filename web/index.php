<?php
$host = getenv('DB_HOST') ?: 'db';
$db   = getenv('DB_NAME') ?: 'jelajahnusa';
$user = getenv('DB_USER') ?: 'jn_app';
$pass = getenv('DB_PASSWORD') ?: '';
$rows = [];
$error = null;
try {
    $pdo = new PDO("mysql:host=$host;dbname=$db;charset=utf8mb4", $user, $pass, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION
    ]);
    $rows = $pdo->query("SELECT booking_id, customer_name, destination, booking_date, total_price, status FROM bookings ORDER BY id DESC")->fetchAll(PDO::FETCH_ASSOC);
} catch (Throwable $e) {
    $error = "Database belum siap atau koneksi gagal.";
}
function h($v) { return htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8'); }
?>
<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>JelajahNusa – Booking</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6fb;color:#182230;font:16px system-ui}
header{background:#123b63;color:white;padding:28px max(5vw,20px)}
main{max-width:1000px;margin:30px auto;padding:0 18px}.panel{background:white;border-radius:14px;padding:22px;box-shadow:0 8px 28px #102a4310}
table{width:100%;border-collapse:collapse;margin-top:16px}th,td{text-align:left;padding:12px;border-bottom:1px solid #e7edf4}
th{color:#526477;font-size:13px}.pill{padding:4px 9px;border-radius:20px;background:#e6f6ec;color:#17683a;font-size:12px}
.muted{color:#617184}.grid{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}.stat{background:#edf4fb;padding:14px 18px;border-radius:10px}
a{color:#1769aa}
</style></head>
<body>
<header><h1>JelajahNusa</h1><div>Booking perjalanan · Local Cloud Lab</div></header>
<main><section class="panel">
<h2>Daftar pemesanan</h2>
<p class="muted">Website PHP 8 yang mengambil data dari MySQL melalui jaringan internal Docker.</p>
<?php if ($error): ?><p><?=h($error)?></p><?php else: ?>
<div class="grid"><div class="stat"><b><?=count($rows)?></b><br><small>Total booking contoh</small></div><div class="stat"><b>PHP 8</b><br><small>Web runtime</small></div><div class="stat"><b>MySQL</b><br><small>Database</small></div></div>
<table><thead><tr><th>ID</th><th>Pelanggan</th><th>Destinasi</th><th>Tanggal</th><th>Total</th><th>Status</th></tr></thead><tbody>
<?php foreach ($rows as $r): ?><tr>
<td><?=h($r['booking_id'])?></td><td><?=h($r['customer_name'])?></td><td><?=h($r['destination'])?></td><td><?=h($r['booking_date'])?></td>
<td>Rp <?=number_format((float)$r['total_price'],0,',','.')?></td><td><span class="pill"><?=h($r['status'])?></span></td>
</tr><?php endforeach; ?>
</tbody></table>
<?php endif; ?>
<p class="muted">API: <a href="/api/health">health</a> · <a href="/api/version">version</a> · <a href="/api/bookings">bookings JSON</a></p>
</section></main></body></html>
