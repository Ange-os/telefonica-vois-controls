-- Schema demo (descartable) — Cooperativa Telefónica Merlo

CREATE TABLE IF NOT EXISTS socios (
    id SERIAL PRIMARY KEY,
    nro_socio VARCHAR(40) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    telefono VARCHAR(20),
    plan VARCHAR(50),
    saldo DECIMAL(10, 2) DEFAULT 0,
    rol VARCHAR(20) DEFAULT 'socio',
    username VARCHAR(40) UNIQUE,
    dni VARCHAR(20),
    nro_cuenta VARCHAR(20),
    fecha_creacion TIMESTAMP DEFAULT NOW(),
    ultimo_login TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cuentas (
    nro_cuenta VARCHAR(20) PRIMARY KEY,
    dni_titular VARCHAR(20) NOT NULL,
    nombre_titular VARCHAR(100) NOT NULL,
    socio_titular_id INTEGER REFERENCES socios(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS facturas (
    id SERIAL PRIMARY KEY,
    socio_id INTEGER REFERENCES socios(id) ON DELETE CASCADE,
    periodo VARCHAR(10),
    monto DECIMAL(10, 2),
    vencimiento DATE,
    estado VARCHAR(20) DEFAULT 'pendiente'
);

CREATE TABLE IF NOT EXISTS reclamos (
    id SERIAL PRIMARY KEY,
    socio_id INTEGER REFERENCES socios(id) ON DELETE SET NULL,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    reclamo TEXT NOT NULL,
    direccion VARCHAR(255) NOT NULL,
    referencia VARCHAR(255),
    latitud DECIMAL(10, 7),
    longitud DECIMAL(10, 7),
    telefono_contacto VARCHAR(30),
    estado VARCHAR(30) DEFAULT 'abierto',
    fecha_creacion TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS comercios (
    id SERIAL PRIMARY KEY,
    socio_id INTEGER REFERENCES socios(id) ON DELETE SET NULL,
    nombre VARCHAR(120) NOT NULL,
    rubro VARCHAR(80) NOT NULL,
    direccion VARCHAR(255) NOT NULL,
    telefono VARCHAR(30),
    beneficio VARCHAR(255),
    estado VARCHAR(30) DEFAULT 'pendiente',
    fecha_creacion TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chat_mensajes (
    id SERIAL PRIMARY KEY,
    socio_id INTEGER NOT NULL REFERENCES socios(id) ON DELETE CASCADE,
    rol VARCHAR(10) NOT NULL,
    contenido TEXT NOT NULL,
    fecha TIMESTAMP DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_chat_mensajes_socio ON chat_mensajes (socio_id, id DESC);

CREATE TABLE IF NOT EXISTS agente_eventos (
    id SERIAL PRIMARY KEY,
    fecha TIMESTAMP DEFAULT NOW(),
    canal VARCHAR(10) NOT NULL DEFAULT 'texto',
    rol VARCHAR(10) NOT NULL DEFAULT 'anon',
    tema VARCHAR(60) NOT NULL DEFAULT 'general',
    origen VARCHAR(10) NOT NULL DEFAULT 'llm',
    duracion_audio_ms INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_agente_eventos_fecha ON agente_eventos (fecha);

CREATE TABLE IF NOT EXISTS novedades (
    id SERIAL PRIMARY KEY,
    titulo VARCHAR(200) NOT NULL,
    texto TEXT NOT NULL,
    fecha DATE DEFAULT CURRENT_DATE,
    imagen VARCHAR(255) DEFAULT '',
    activo BOOLEAN DEFAULT TRUE,
    creado_por INTEGER REFERENCES socios(id) ON DELETE SET NULL,
    fecha_creacion TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_socios_nro ON socios(nro_socio);
CREATE INDEX IF NOT EXISTS idx_facturas_socio ON facturas(socio_id);
CREATE INDEX IF NOT EXISTS idx_reclamos_estado ON reclamos(estado);
CREATE INDEX IF NOT EXISTS idx_comercios_estado ON comercios(estado);

INSERT INTO socios (nro_socio, nombre, email, password_hash, telefono, plan, saldo, rol, username, dni, nro_cuenta) VALUES
(
    '1001',
    'María Gómez',
    'maria.gomez@example.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8i',
    '2664-111111',
    '300mb',
    2500.00,
    'socio',
    '1001',
    '27111222',
    '1001'
),
(
    '1002',
    'Juan Pérez',
    'juan.perez@example.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8i',
    '2664-222222',
    '600mb',
    0.00,
    'socio',
    '1002',
    '30122333',
    '1002'
),
(
    '1003',
    'Ana Rodríguez',
    'ana.rodriguez@example.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8i',
    '2664-333333',
    '100mb',
    890.50,
    'socio',
    '1003',
    '32133444',
    '1003'
),
(
    'admin',
    'Admin Cooperativa',
    'admin@coopmerlo.example',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8i',
    '2664-000000',
    NULL,
    0.00,
    'admin',
    'admin',
    NULL,
    NULL
)
ON CONFLICT (nro_socio) DO NOTHING;

INSERT INTO cuentas (nro_cuenta, dni_titular, nombre_titular, socio_titular_id)
SELECT v.nro_cuenta, v.dni_titular, v.nombre_titular, s.id
FROM (
    VALUES
        ('1001', '27111222', 'María Gómez'),
        ('1002', '30122333', 'Juan Pérez'),
        ('1003', '32133444', 'Ana Rodríguez')
) AS v(nro_cuenta, dni_titular, nombre_titular)
JOIN socios s ON s.nro_socio = v.nro_cuenta
ON CONFLICT (nro_cuenta) DO NOTHING;

INSERT INTO facturas (socio_id, periodo, monto, vencimiento, estado)
SELECT s.id, v.periodo, v.monto, v.vencimiento::date, v.estado
FROM socios s
JOIN (
    VALUES
        ('1001', '2026-04', 4500.00, '2026-05-10', 'pagada'),
        ('1001', '2026-05', 4500.00, '2026-06-10', 'pagada'),
        ('1001', '2026-06', 4500.00, '2026-07-10', 'pagada'),
        ('1001', '2026-07', 4500.00, '2026-08-10', 'pendiente'),
        ('1001', '2026-08', 4500.00, '2026-09-10', 'pendiente'),
        ('1002', '2026-07', 7800.00, '2026-08-10', 'pagada'),
        ('1002', '2026-08', 7800.00, '2026-09-10', 'pendiente'),
        ('1003', '2026-07', 3200.00, '2026-08-10', 'vencida'),
        ('1003', '2026-08', 3200.00, '2026-09-10', 'pendiente')
) AS v(nro_socio, periodo, monto, vencimiento, estado)
  ON s.nro_socio = v.nro_socio
WHERE NOT EXISTS (
    SELECT 1 FROM facturas f WHERE f.socio_id = s.id AND f.periodo = v.periodo
);

INSERT INTO comercios (nombre, rubro, direccion, telefono, beneficio, estado)
SELECT * FROM (VALUES
    ('Farmacia del Valle', 'Salud', 'Av. del Sol 120', '2664-555101', '10% con carnet de socio', 'aprobado'),
    ('Mercado Serrano', 'Almacén', 'San Martín 45', '2664-555202', 'Envío gratis +$5000', 'aprobado'),
    ('TecnoMerlo', 'Electrónica', 'Pedernera 88', '2664-555303', '12 cuotas sin interés', 'aprobado'),
    ('Café La Terminal', 'Gastronomía', 'Terminal de ómnibus', '2664-555404', '2x1 en medialunas (mañana)', 'aprobado'),
    ('Panadería El Trigal', 'Gastronomía', 'Belgrano 210', '2664-555505', '15% en facturas +$3000', 'pendiente'),
    ('Ferretería Norte', 'Ferretería', 'Av. España 77', '2664-555606', '10% en herramientas de mano', 'pendiente'),
    ('Óptica Sierra', 'Salud', 'San Martín 302', '2664-555707', '20% en anteojos recetados', 'pendiente'),
    ('Librería Página 12', 'Educación', 'Pedernera 15', '2664-555808', '2x1 en útiles escolares', 'pendiente'),
    ('Taller Don Pepe', 'Automotor', 'Ruta 1 km 3', '2664-555909', 'Alineación a precio socio', 'pendiente')
) AS v(nombre, rubro, direccion, telefono, beneficio, estado)
WHERE NOT EXISTS (SELECT 1 FROM comercios LIMIT 1);

INSERT INTO reclamos (nombre, apellido, reclamo, direccion, referencia, latitud, longitud, telefono_contacto, estado)
SELECT * FROM (VALUES
    ('María', 'Gómez', 'Sin señal de internet desde anoche en el barrio Las Vertientes.', 'Av. del Sol 450', 'Casa esquina, portón verde', -32.3421, -65.0138, '2664-111111', 'abierto'),
    ('Carlos', 'Pérez', 'Corte intermitente de telefonía fija. Se corta cada 20 minutos.', 'San Martín 128', 'Frente a la plaza', -32.3448, -65.0162, '2664-222222', 'abierto'),
    ('Ana', 'López', 'El decodificador de TV no enciende después del corte de luz.', 'Pedernera 88', 'Dpto 2', -32.3472, -65.0185, '2664-333333', 'abierto'),
    ('Luis', 'Martínez', 'Factura duplicada del período julio. Pedí revisión de saldo.', 'Belgrano 210', NULL::varchar, -32.3490, -65.0144, '2664-444444', 'abierto'),
    ('Sofía', 'Ruiz', 'Baja velocidad en horario pico, menos de 20 mb en plan 300.', 'Ruta 5 km 2', 'Almacén El Cruce', -32.3515, -65.0210, '2664-555555', 'abierto')
) AS v(nombre, apellido, reclamo, direccion, referencia, latitud, longitud, telefono_contacto, estado)
WHERE NOT EXISTS (SELECT 1 FROM reclamos LIMIT 1);

-- Trámites demo del socio 1001
UPDATE reclamos r
SET socio_id = s.id
FROM socios s
WHERE s.nro_socio = '1001'
  AND r.nombre = 'María'
  AND r.apellido = 'Gómez'
  AND r.socio_id IS NULL;

INSERT INTO reclamos (socio_id, nombre, apellido, reclamo, direccion, referencia, latitud, longitud, telefono_contacto, estado)
SELECT s.id, v.nombre, v.apellido, v.reclamo, v.direccion, v.referencia, v.latitud, v.longitud, v.telefono, v.estado
FROM socios s
JOIN (
    VALUES
        ('María', 'Gómez', 'Solicité revisión de cableado externo: se corta con lluvia.', 'Av. del Sol 450', 'Portón verde', -32.3421, -65.0138, '2664-111111', 'en_proceso'),
        ('María', 'Gómez', 'Cambio de domicilio del servicio de internet.', 'Belgrano 90', NULL::varchar, -32.3450, -65.0150, '2664-111111', 'cerrado')
) AS v(nombre, apellido, reclamo, direccion, referencia, latitud, longitud, telefono, estado)
  ON s.nro_socio = '1001'
WHERE NOT EXISTS (
    SELECT 1 FROM reclamos r WHERE r.socio_id = s.id AND r.reclamo = v.reclamo
);

INSERT INTO comercios (socio_id, nombre, rubro, direccion, telefono, beneficio, estado)
SELECT s.id, v.nombre, v.rubro, v.direccion, v.telefono, v.beneficio, v.estado
FROM socios s
JOIN (
    VALUES
        ('Kiosco Doña María', 'Almacén', 'Av. del Sol 452', '2664-111111', '5% con carnet de socio', 'pendiente'),
        ('Taller de Costura Gómez', 'Servicios', 'San Martín 50', '2664-111112', '10% en arreglos', 'aprobado')
) AS v(nombre, rubro, direccion, telefono, beneficio, estado)
  ON s.nro_socio = '1001'
WHERE NOT EXISTS (
    SELECT 1 FROM comercios c WHERE c.socio_id = s.id AND c.nombre = v.nombre
);

INSERT INTO novedades (titulo, texto, fecha, imagen)
SELECT * FROM (VALUES
    (
        'Ganador de la Moto Blitz 110 0 km',
        'En el día de hoy, 29 de julio, el Consejo de Administración de la Cooperativa Telefónica Merlo entregó la moto Blitz 110 0 km del sorteo institucional.',
        '2026-07-29'::date,
        'n1.jpg'
    ),
    (
        'Firma del Convenio con la Municipalidad de Cortaderas',
        'El 16 de julio se firmó un convenio de colaboración con la Municipalidad de Cortaderas.',
        '2026-07-16'::date,
        'n2.jpg'
    ),
    (
        'Conversatorio «Mesa de Fraternidad Interreligiosa»',
        'En el marco del 3er Merlo Activo, la cooperativa organizó un encuentro de diálogo comunitario.',
        '2026-07-17'::date,
        'n3.jpg'
    ),
    (
        'Guía comercial abierta',
        'Incorporación a la Guía Comercial de la cooperativa, abierta a comerciantes de la zona.',
        '2026-07-01'::date,
        'n4.jpg'
    ),
    (
        'Reinauguración de Merlo TV',
        'Nuevo estudio y equipamiento. El canal más grande de televisión del norte puntano.',
        '2025-05-12'::date,
        'n5.jpg'
    )
) AS v(titulo, texto, fecha, imagen)
WHERE NOT EXISTS (SELECT 1 FROM novedades LIMIT 1);
