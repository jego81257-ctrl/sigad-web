-- SIGAD OS — Script de inicialización de base de datos
-- Se ejecuta automáticamente en el primer arranque de Docker

-- Datos semilla de modelos de compatibilidad
INSERT INTO modelos_compatibilidad (marca, modelo, ram_max_gb, ram_slots, ssd_max_gb, ssd_tipo, soporta_backup, notas)
VALUES
  ('Lenovo', 'ThinkPad E15 Gen 4', 32, 2, 2048, 'NVMe M.2', true, 'Soporta hasta 2x16GB DDR4'),
  ('Lenovo', 'ThinkPad E14 Gen 5', 48, 2, 2048, 'NVMe M.2', true, NULL),
  ('Dell', 'OptiPlex 3000', 64, 4, 4096, 'NVMe M.2 + SATA', true, 'Desktop pequeño formato'),
  ('Dell', 'Latitude 5540', 32, 2, 2048, 'NVMe M.2', true, NULL),
  ('HP', 'ProBook 450 G9', 32, 2, 2048, 'NVMe M.2', true, NULL),
  ('HP', 'EliteBook 840 G10', 64, 2, 4096, 'NVMe M.2', true, 'Requiere módulo WWAN para backup celular'),
  ('HP', 'ProDesk 400 G9', 64, 4, 4096, 'NVMe + SATA', true, NULL),
  ('ASUS', 'ExpertBook B2 B2402', 32, 2, 2048, 'NVMe M.2', false, 'No compatible con agente Veeam'),
  ('Acer', 'Veriton N4710G', 32, 2, 1024, 'SATA M.2', true, 'MiniPC — solo 1 slot NVMe')
ON CONFLICT DO NOTHING;

-- Insumos de inventario iniciales
INSERT INTO insumos_inventario (nombre, categoria, stock_actual, stock_minimo, unidad, costo_unitario)
VALUES
  ('Caja de cartón laptop 15"', 'Empaque', 50, 10, 'und', 3500),
  ('Caja de cartón desktop', 'Empaque', 20, 5, 'und', 5000),
  ('Cinta de embalaje transparente (rollo)', 'Empaque', 30, 8, 'und', 2500),
  ('Burbuja de plástico protectora (m)', 'Empaque', 100, 20, 'm', 800),
  ('Cable HDMI 1.5m', 'Cables', 15, 5, 'und', 12000),
  ('Cable de poder IEC C13', 'Cables', 25, 8, 'und', 8000),
  ('Mouse USB básico', 'Accesorios', 10, 5, 'und', 15000),
  ('Licencia Windows 11 Pro (OEM)', 'Licencias', 0, 5, 'und', 280000),
  ('USB Acronis booteable', 'Herramientas', 3, 2, 'und', 0)
ON CONFLICT DO NOTHING;
