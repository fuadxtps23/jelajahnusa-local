const express = require('express');
const mysql = require('mysql2/promise');
const app = express();
app.use(express.json());

const version = '2.0.0';
const pool = mysql.createPool({
  host: process.env.DB_HOST || 'localhost',
  user: process.env.DB_USER || 'jn_app',
  password: process.env.DB_PASSWORD || '',
  database: process.env.DB_NAME || 'jelajahnusa',
  waitForConnections: true,
  connectionLimit: 5
});

app.get('/api/health', (_req, res) => res.status(200).json({status:'ok'}));
app.get('/api/version', (_req, res) => res.json({version}));
app.get('/api/bookings', async (_req, res) => {
  try {
    const [rows] = await pool.query(
      'SELECT booking_id, customer_name, destination, booking_date, total_price, status FROM bookings ORDER BY id DESC'
    );
    res.json(rows);
  } catch (err) {
    res.status(503).json({error:'Database unavailable'});
  }
});

const port = Number(process.env.PORT || 3000);
if (require.main === module) {
  app.listen(port, '0.0.0.0', () => console.log(`JelajahNusa API listening on ${port}`));
}
module.exports = app;
