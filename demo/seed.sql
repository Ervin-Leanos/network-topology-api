INSERT INTO devices (hostname, ip_address, mac_address, device_type, status)
SELECT 'demo-server', '192.0.2.10'::inet, '02:00:00:00:00:10'::macaddr,
       'server', 'online'
WHERE NOT EXISTS (
    SELECT 1 FROM devices WHERE ip_address = '192.0.2.10'::inet
);
