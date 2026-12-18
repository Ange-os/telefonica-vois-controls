from app.config import settings
from app.database import get_cursor
from app.utils.security import hash_password

SEED_PASSWORD = "demo1234"
SEED_SOCIOS = ("1001", "1002", "1003", "admin")


def ensure_schema() -> None:
    """Migraciones ligeras para volúmenes Postgres ya existentes."""
    statements = [
        "ALTER TABLE socios ADD COLUMN IF NOT EXISTS rol VARCHAR(20) DEFAULT 'socio'",
        "ALTER TABLE socios ALTER COLUMN nro_socio TYPE VARCHAR(40)",
        "ALTER TABLE socios ADD COLUMN IF NOT EXISTS username VARCHAR(40)",
        "ALTER TABLE socios ADD COLUMN IF NOT EXISTS dni VARCHAR(20)",
        "ALTER TABLE socios ADD COLUMN IF NOT EXISTS nro_cuenta VARCHAR(20)",
        """
        CREATE TABLE IF NOT EXISTS cuentas (
            nro_cuenta VARCHAR(20) PRIMARY KEY,
            dni_titular VARCHAR(20) NOT NULL,
            nombre_titular VARCHAR(100) NOT NULL,
            socio_titular_id INTEGER REFERENCES socios(id) ON DELETE SET NULL
        )
        """,
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_socios_username ON socios (username)",
        "CREATE INDEX IF NOT EXISTS idx_socios_nro_cuenta ON socios (nro_cuenta)",
        """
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
        )
        """,
        """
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
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS novedades (
            id SERIAL PRIMARY KEY,
            titulo VARCHAR(200) NOT NULL,
            texto TEXT NOT NULL,
            fecha DATE DEFAULT CURRENT_DATE,
            imagen VARCHAR(255) DEFAULT '',
            activo BOOLEAN DEFAULT TRUE,
            creado_por INTEGER REFERENCES socios(id) ON DELETE SET NULL,
            fecha_creacion TIMESTAMP DEFAULT NOW()
        )
        """,
        "ALTER TABLE novedades ADD COLUMN IF NOT EXISTS imagen VARCHAR(255) DEFAULT ''",
        """
        CREATE TABLE IF NOT EXISTS guia_contactos (
            id SERIAL PRIMARY KEY,
            nombre VARCHAR(120) NOT NULL,
            telefono VARCHAR(30),
            direccion VARCHAR(255) NOT NULL,
            activo BOOLEAN DEFAULT TRUE,
            fecha_creacion TIMESTAMP DEFAULT NOW()
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS viajes (
            id SERIAL PRIMARY KEY,
            slug VARCHAR(80) UNIQUE NOT NULL,
            titulo VARCHAR(160) NOT NULL,
            subtitulo VARCHAR(160) DEFAULT '',
            fecha_texto VARCHAR(160) DEFAULT '',
            aereos_texto VARCHAR(255) DEFAULT '',
            incluye JSONB DEFAULT '[]'::jsonb,
            imagen_portada VARCHAR(255) DEFAULT '',
            imagenes JSONB DEFAULT '[]'::jsonb,
            activo BOOLEAN DEFAULT TRUE,
            orden INT DEFAULT 0,
            fecha_creacion TIMESTAMP DEFAULT NOW()
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS chat_mensajes (
            id SERIAL PRIMARY KEY,
            socio_id INTEGER NOT NULL REFERENCES socios(id) ON DELETE CASCADE,
            rol VARCHAR(10) NOT NULL,
            contenido TEXT NOT NULL,
            fecha TIMESTAMP DEFAULT NOW()
        )
        """,
        "CREATE INDEX IF NOT EXISTS idx_chat_mensajes_socio ON chat_mensajes (socio_id, id DESC)",
        """
        CREATE TABLE IF NOT EXISTS agente_eventos (
            id SERIAL PRIMARY KEY,
            fecha TIMESTAMP DEFAULT NOW(),
            canal VARCHAR(10) NOT NULL DEFAULT 'texto',
            rol VARCHAR(10) NOT NULL DEFAULT 'anon',
            tema VARCHAR(60) NOT NULL DEFAULT 'general',
            origen VARCHAR(10) NOT NULL DEFAULT 'llm',
            duracion_audio_ms INTEGER NOT NULL DEFAULT 0
        )
        """,
        "CREATE INDEX IF NOT EXISTS idx_agente_eventos_fecha ON agente_eventos (fecha)",
    ]
    with get_cursor() as cur:
        for stmt in statements:
            cur.execute(stmt)


def ensure_seed_passwords() -> None:
    password_hash = hash_password(SEED_PASSWORD)
    with get_cursor() as cur:
        cur.execute(
            """
            UPDATE socios
            SET password_hash = %s
            WHERE nro_socio = ANY(%s)
            """,
            (password_hash, list(SEED_SOCIOS)),
        )
        cur.execute(
            """
            INSERT INTO socios (nro_socio, nombre, email, password_hash, telefono, plan, saldo, rol)
            VALUES ('admin', 'Admin Cooperativa', 'admin@coopmerlo.example', %s, '2664-000000', NULL, 0, 'admin')
            ON CONFLICT (nro_socio) DO UPDATE SET rol = 'admin', password_hash = EXCLUDED.password_hash
            """,
            (password_hash,),
        )
        cur.execute("SELECT COUNT(*) AS c FROM comercios")
        if cur.fetchone()["c"] == 0:
            cur.execute(
                """
                INSERT INTO comercios (nombre, rubro, direccion, telefono, beneficio, estado) VALUES
                ('Farmacia del Valle', 'Salud', 'Av. del Sol 120', '2664-555101', '10%% con carnet de socio', 'aprobado'),
                ('Mercado Serrano', 'Almacén', 'San Martín 45', '2664-555202', 'Envío gratis +$5000', 'aprobado'),
                ('TecnoMerlo', 'Electrónica', 'Pedernera 88', '2664-555303', '12 cuotas sin interés', 'aprobado'),
                ('Café La Terminal', 'Gastronomía', 'Terminal de ómnibus', '2664-555404', '2x1 en medialunas (mañana)', 'aprobado')
                """
            )
        comercios_demo = [
            ("Panadería El Trigal", "Gastronomía", "Belgrano 210", "2664-555505", "15% en facturas +$3000", "pendiente"),
            ("Ferretería Norte", "Ferretería", "Av. España 77", "2664-555606", "10% en herramientas de mano", "pendiente"),
            ("Óptica Sierra", "Salud", "San Martín 302", "2664-555707", "20% en anteojos recetados", "pendiente"),
            ("Librería Página 12", "Educación", "Pedernera 15", "2664-555808", "2x1 en útiles escolares", "pendiente"),
            ("Taller Don Pepe", "Automotor", "Ruta 1 km 3", "2664-555909", "Alineación a precio socio", "pendiente"),
        ]
        for nombre, rubro, direccion, telefono, beneficio, estado in comercios_demo:
            cur.execute("SELECT 1 FROM comercios WHERE nombre = %s LIMIT 1", (nombre,))
            if cur.fetchone() is None:
                cur.execute(
                    """
                    INSERT INTO comercios (nombre, rubro, direccion, telefono, beneficio, estado)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (nombre, rubro, direccion, telefono, beneficio, estado),
                )
        reclamos_demo = [
            (
                "María",
                "Gómez",
                "Sin señal de internet desde anoche en el barrio Las Vertientes.",
                "Av. del Sol 450",
                "Casa esquina, portón verde",
                -32.3421,
                -65.0138,
                "2664-111111",
            ),
            (
                "Carlos",
                "Pérez",
                "Corte intermitente de telefonía fija. Se corta cada 20 minutos.",
                "San Martín 128",
                "Frente a la plaza",
                -32.3448,
                -65.0162,
                "2664-222222",
            ),
            (
                "Ana",
                "López",
                "El decodificador de TV no enciende después del corte de luz.",
                "Pedernera 88",
                "Dpto 2",
                -32.3472,
                -65.0185,
                "2664-333333",
            ),
            (
                "Luis",
                "Martínez",
                "Factura duplicada del período julio. Pedí revisión de saldo.",
                "Belgrano 210",
                None,
                -32.3490,
                -65.0144,
                "2664-444444",
            ),
            (
                "Sofía",
                "Ruiz",
                "Baja velocidad en horario pico, menos de 20 mb en plan 300.",
                "Ruta 5 km 2",
                "Almacén El Cruce",
                -32.3515,
                -65.0210,
                "2664-555555",
            ),
        ]
        for rec in reclamos_demo:
            cur.execute(
                """
                SELECT 1 FROM reclamos
                WHERE nombre = %s AND apellido = %s AND reclamo = %s
                LIMIT 1
                """,
                (rec[0], rec[1], rec[2]),
            )
            if cur.fetchone() is None:
                cur.execute(
                    """
                    INSERT INTO reclamos (
                        nombre, apellido, reclamo, direccion, referencia,
                        latitud, longitud, telefono_contacto, estado
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'abierto')
                    """,
                    rec,
                )
        # Trámites demo del socio 1001 (María Gómez)
        cur.execute("SELECT id FROM socios WHERE nro_socio = '1001' LIMIT 1")
        socio_1001 = cur.fetchone()
        if socio_1001:
            sid = socio_1001["id"]
            cur.execute(
                """
                UPDATE reclamos
                SET socio_id = %s
                WHERE nombre = 'María' AND apellido = 'Gómez' AND socio_id IS NULL
                """,
                (sid,),
            )
            tramites_reclamos = [
                (
                    "María",
                    "Gómez",
                    "Solicité revisión de cableado externo: se corta con lluvia.",
                    "Av. del Sol 450",
                    "Portón verde",
                    -32.3421,
                    -65.0138,
                    "2664-111111",
                    "en_proceso",
                ),
                (
                    "María",
                    "Gómez",
                    "Cambio de domicilio del servicio de internet.",
                    "Belgrano 90",
                    None,
                    -32.3450,
                    -65.0150,
                    "2664-111111",
                    "cerrado",
                ),
            ]
            for rec in tramites_reclamos:
                cur.execute(
                    """
                    SELECT 1 FROM reclamos
                    WHERE socio_id = %s AND reclamo = %s
                    LIMIT 1
                    """,
                    (sid, rec[2]),
                )
                if cur.fetchone() is None:
                    cur.execute(
                        """
                        INSERT INTO reclamos (
                            socio_id, nombre, apellido, reclamo, direccion, referencia,
                            latitud, longitud, telefono_contacto, estado
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (sid, *rec),
                    )
            tramites_comercios = [
                (
                    "Kiosco Doña María",
                    "Almacén",
                    "Av. del Sol 452",
                    "2664-111111",
                    "5% con carnet de socio",
                    "pendiente",
                ),
                (
                    "Taller de Costura Gómez",
                    "Servicios",
                    "San Martín 50",
                    "2664-111112",
                    "10% en arreglos",
                    "aprobado",
                ),
            ]
            for nombre, rubro, direccion, telefono, beneficio, estado in tramites_comercios:
                cur.execute(
                    "SELECT 1 FROM comercios WHERE socio_id = %s AND nombre = %s LIMIT 1",
                    (sid, nombre),
                )
                if cur.fetchone() is None:
                    cur.execute(
                        """
                        INSERT INTO comercios (
                            socio_id, nombre, rubro, direccion, telefono, beneficio, estado
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """,
                        (sid, nombre, rubro, direccion, telefono, beneficio, estado),
                    )
        cur.execute("UPDATE socios SET username = nro_socio WHERE username IS NULL")
        cuentas_demo = [
            ("1001", "27111222", "María Gómez"),
            ("1002", "30122333", "Juan Pérez"),
            ("1003", "32133444", "Ana Rodríguez"),
        ]
        for nro, dni, nombre in cuentas_demo:
            cur.execute("SELECT id FROM socios WHERE nro_socio = %s LIMIT 1", (nro,))
            titular = cur.fetchone()
            titular_id = titular["id"] if titular else None
            cur.execute(
                """
                INSERT INTO cuentas (nro_cuenta, dni_titular, nombre_titular, socio_titular_id)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (nro_cuenta) DO UPDATE SET
                    dni_titular = EXCLUDED.dni_titular,
                    nombre_titular = EXCLUDED.nombre_titular,
                    socio_titular_id = COALESCE(cuentas.socio_titular_id, EXCLUDED.socio_titular_id)
                """,
                (nro, dni, nombre, titular_id),
            )
            cur.execute(
                """
                UPDATE socios
                SET nro_cuenta = %s, dni = COALESCE(dni, %s)
                WHERE nro_socio = %s
                """,
                (nro, dni, nro),
            )
        extra_facturas = [
            ("1001", "2026-04", 4500.00, "2026-05-10", "pagada"),
            ("1001", "2026-05", 4500.00, "2026-06-10", "pagada"),
        ]
        for nro, periodo, monto, vencimiento, estado in extra_facturas:
            cur.execute(
                """
                INSERT INTO facturas (socio_id, periodo, monto, vencimiento, estado)
                SELECT s.id, %s, %s, %s::date, %s
                FROM socios s
                WHERE s.nro_socio = %s
                  AND NOT EXISTS (
                    SELECT 1 FROM facturas f
                    WHERE f.socio_id = s.id AND f.periodo = %s
                  )
                """,
                (periodo, monto, vencimiento, estado, nro, periodo),
            )
        cur.execute("SELECT COUNT(*) AS c FROM novedades")
        if cur.fetchone()["c"] == 0:
            cur.execute(
                """
                INSERT INTO novedades (titulo, texto, fecha, imagen) VALUES
                (
                  'Ganador de la Moto Blitz 110 0 km',
                  'En el día de hoy, 29 de julio, el Consejo de Administración de la Cooperativa Telefónica Merlo entregó la moto Blitz 110 0 km del sorteo institucional. Felicitamos al socio ganador y agradecemos a quienes participaron.',
                  '2026-07-29',
                  'n1.jpg'
                ),
                (
                  'Firma del Convenio con la Municipalidad de Cortaderas',
                  'El 16 de julio, el Presidente del Consejo de Administración Prof. Franco Orqueida y autoridades de la Municipalidad de Cortaderas firmaron un convenio de colaboración para potenciar servicios y desarrollo comunitario.',
                  '2026-07-16',
                  'n2.jpg'
                ),
                (
                  'Conversatorio «Mesa de Fraternidad Interreligiosa»',
                  'En el marco del 3er Merlo Activo, la Cooperativa Telefónica Merlo organizó el conversatorio Mesa de Fraternidad Interreligiosa, un encuentro de diálogo y comunidad.',
                  '2026-07-17',
                  'n3.jpg'
                ),
                (
                  'Guía comercial abierta',
                  'La Guía Comercial de la cooperativa está abierta a comerciantes de la zona. Los socios pueden consultar comercios adheridos y beneficios desde la web y el asistente.',
                  '2026-07-01',
                  'n4.jpg'
                ),
                (
                  'Reinauguración de Merlo TV',
                  'Merlo TV reinauguró su estudio con nuevo equipamiento. El canal más grande de televisión del norte puntano sigue informando a la comunidad, ahora también con streaming.',
                  '2025-05-12',
                  'n5.jpg'
                )
                """
            )
        else:
            cur.execute(
                """
                UPDATE novedades SET imagen = v.imagen
                FROM (VALUES
                    ('Ganador de la Moto Blitz 110 0 km', 'n1.jpg'),
                    ('Ganador del sorteo institucional', 'n1.jpg'),
                    ('Firma del Convenio con la Municipalidad de Cortaderas', 'n2.jpg'),
                    ('Convenio con Municipalidad de Cortaderas', 'n2.jpg'),
                    ('Conversatorio «Mesa de Fraternidad Interreligiosa»', 'n3.jpg'),
                    ('Mesa de Fraternidad Interreligiosa', 'n3.jpg'),
                    ('Guía comercial abierta', 'n4.jpg'),
                    ('Reinauguración de Merlo TV', 'n5.jpg')
                ) AS v(titulo, imagen)
                WHERE novedades.titulo = v.titulo
                  AND (
                    novedades.imagen IS NULL
                    OR novedades.imagen = ''
                    OR novedades.imagen LIKE 'n%.png'
                    OR novedades.imagen LIKE '/assets/novedades/n%.png'
                  )
                """
            )
            demos = [
                (
                    "Ganador de la Moto Blitz 110 0 km",
                    "En el día de hoy, 29 de julio, el Consejo de Administración de la Cooperativa Telefónica Merlo entregó la moto Blitz 110 0 km del sorteo institucional. Felicitamos al socio ganador y agradecemos a quienes participaron.",
                    "2026-07-29",
                    "n1.jpg",
                ),
                (
                    "Firma del Convenio con la Municipalidad de Cortaderas",
                    "El 16 de julio, el Presidente del Consejo de Administración Prof. Franco Orqueida y autoridades de la Municipalidad de Cortaderas firmaron un convenio de colaboración para potenciar servicios y desarrollo comunitario.",
                    "2026-07-16",
                    "n2.jpg",
                ),
                (
                    "Conversatorio «Mesa de Fraternidad Interreligiosa»",
                    "En el marco del 3er Merlo Activo, la Cooperativa Telefónica Merlo organizó el conversatorio Mesa de Fraternidad Interreligiosa, un encuentro de diálogo y comunidad.",
                    "2026-07-17",
                    "n3.jpg",
                ),
                (
                    "Guía comercial abierta",
                    "La Guía Comercial de la cooperativa está abierta a comerciantes de la zona. Los socios pueden consultar comercios adheridos y beneficios desde la web y el asistente.",
                    "2026-07-01",
                    "n4.jpg",
                ),
                (
                    "Reinauguración de Merlo TV",
                    "Merlo TV reinauguró su estudio con nuevo equipamiento. El canal más grande de televisión del norte puntano sigue informando a la comunidad, ahora también con streaming.",
                    "2025-05-12",
                    "n5.jpg",
                ),
            ]
            for titulo, texto, fecha, imagen in demos:
                cur.execute("SELECT 1 FROM novedades WHERE titulo = %s LIMIT 1", (titulo,))
                if cur.fetchone() is None:
                    cur.execute(
                        """
                        INSERT INTO novedades (titulo, texto, fecha, imagen)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (titulo, texto, fecha, imagen),
                    )


def ensure_guia_and_viajes_seed() -> None:
    import json

    guia_demo = [
        ("Cooperativa Telefónica Merlo — Central", "02656 – 475 200", "Poeta Agüero 770"),
        ("Turismo Cooperativa", "2665-016854", "Poeta Agüero 770, planta baja of. 1"),
        ("Internet y Fibra", "02656 – 474 007", "Poeta Agüero 770"),
        ("Televisión / Merlo TV", "02656 – 475 600", "Poeta Agüero 770"),
        ("GNC", "02656 – 474 051", "Ruta 1 km 2"),
        ("Gas envasado", "02656 – 475 077", "Depósito Merlo"),
        ("Sepelio", "02656 – 478 455", "Poeta Agüero 770"),
        ("Farmacia del Valle", "2664-555101", "Av. del Sol 120"),
        ("Mercado Serrano", "2664-555202", "San Martín 45"),
        ("TecnoMerlo", "2664-555303", "Pedernera 88"),
        ("Café La Terminal", "2664-555404", "Terminal de ómnibus"),
        ("Panadería El Trigal", "2664-555505", "Belgrano 210"),
        ("Ferretería Norte", "2664-555606", "Av. España 77"),
        ("Óptica Sierra", "2664-555707", "San Martín 302"),
    ]
    viajes_demo = [
        {
            "slug": "Aruba-2027",
            "titulo": "ARUBA 2027",
            "subtitulo": "4 De Enero de 2027",
            "fecha_texto": "4 De Enero de 2027",
            "aereos_texto": "Aéreos desde Córdoba por LATAM",
            "incluye": [
                "Equipaje: Artículo personal hasta 3 Kg + Carry on de hasta 10 Kg",
                "08 noches de alojamiento con desayuno en Hotel Aruba Blue Village",
                "Traslados de ingreso y egreso",
                "Asistencia al viajero",
            ],
            "imagen_portada": "Aruba-2027/portada.jpg",
            "imagenes": ["Aruba-2027/1.jpg", "Aruba-2027/2.jpg", "Aruba-2027/3.jpg"],
            "orden": 1,
        },
        {
            "slug": "SALVADOR-DE-BAHÍA-2026",
            "titulo": "SALVADOR DE BAHÍA 2026",
            "subtitulo": "7 de Noviembre",
            "fecha_texto": "7 de Noviembre",
            "aereos_texto": "Aéreos desde Córdoba por GOL",
            "incluye": [
                "Equipaje: Equipaje de mano + Carry on de hasta 13 Kg + Equipaje en bodega de hasta 23 Kg",
                "7 noches de alojamiento con desayuno",
                "Traslados de ingreso y egreso",
                "Régimen según elección",
                "Asistencia al viajero hasta 69 años",
            ],
            "imagen_portada": "SALVADOR-DE-BAHÍA-2026/portada.jpg",
            "imagenes": [
                "SALVADOR-DE-BAHÍA-2026/1.jpg",
                "SALVADOR-DE-BAHÍA-2026/2.jpg",
                "SALVADOR-DE-BAHÍA-2026/3.jpg",
            ],
            "orden": 2,
        },
        {
            "slug": "Florianópolis-2026-2027",
            "titulo": "Florianópolis 2026-2027",
            "subtitulo": "Diciembre, Enero, Febrero y Marzo",
            "fecha_texto": "Diciembre, Enero, Febrero y Marzo",
            "aereos_texto": "Aéreos desde Córdoba por FLYBONDI",
            "incluye": [
                "Equipaje: Carry on + equipaje de mano de hasta 10 Kg + Equipaje en bodega de hasta 15 Kg",
                "7 noches de alojamiento",
                "Traslados de ingreso y egreso",
                "Régimen según elección",
                "Asistencia al viajero hasta 69 años",
            ],
            "imagen_portada": "Florianópolis-2026-2027/portada.png",
            "imagenes": [
                "Florianópolis-2026-2027/1.jpg",
                "Florianópolis-2026-2027/2.jpg",
                "Florianópolis-2026-2027/3.jpg",
            ],
            "orden": 3,
        },
        {
            "slug": "Camboriú-2026-2027",
            "titulo": "Camboriú 2026-2027",
            "subtitulo": "Diciembre, Enero, Febrero y Marzo",
            "fecha_texto": "Diciembre, Enero, Febrero y Marzo",
            "aereos_texto": "Aéreos desde Córdoba por FLYBONDI",
            "incluye": [
                "Equipaje: Carry on + equipaje de mano de hasta 10 Kg + Equipaje en bodega de hasta 15 Kg",
                "7 noches de alojamiento",
                "Traslados de ingreso y egreso",
                "Régimen según elección",
                "Asistencia al viajero hasta 69 años",
            ],
            "imagen_portada": "Camboriú-2026-2027/portada.jpg",
            "imagenes": [
                "Camboriú-2026-2027/1.jpg",
                "Camboriú-2026-2027/2.jpg",
                "Camboriú-2026-2027/3.jpg",
            ],
            "orden": 4,
        },
        {
            "slug": "Punta-Cana+Bayahibe-2026",
            "titulo": "Punta Cana + Bayahibe 2026",
            "subtitulo": "3 DE Noviembre 2026",
            "fecha_texto": "3 DE Noviembre 2026",
            "aereos_texto": "Aéreos desde Córdoba por LATAM",
            "incluye": [
                "8 Noches de alojamiento All Inclusive",
                "4 noches en Bayahibe",
                "4 noches en Punta Cana",
                "Equipaje: Artículo personal de hasta 3 Kg + Carry on de hasta 12 Kg",
                "Excursión: Visita a la Ciudad de Santo Domingo",
                "Traslados de ingreso y egreso",
                "Asistencia al viajero hasta 69 años",
                "Hotelería: Bahía Explore Punta Cana · Viva Dominicus Beach By Wyndham",
            ],
            "imagen_portada": "Punta-Cana+Bayahibe-2026/portada.png",
            "imagenes": [
                "Punta-Cana+Bayahibe-2026/1.jpeg",
                "Punta-Cana+Bayahibe-2026/2.jpg",
                "Punta-Cana+Bayahibe-2026/3.jpg",
            ],
            "orden": 5,
        },
    ]
    with get_cursor() as cur:
        cur.execute("SELECT COUNT(*) AS c FROM guia_contactos")
        if cur.fetchone()["c"] == 0:
            for nombre, telefono, direccion in guia_demo:
                cur.execute(
                    """
                    INSERT INTO guia_contactos (nombre, telefono, direccion)
                    VALUES (%s, %s, %s)
                    """,
                    (nombre, telefono, direccion),
                )
        cur.execute("SELECT COUNT(*) AS c FROM viajes")
        if cur.fetchone()["c"] == 0:
            for v in viajes_demo:
                cur.execute(
                    """
                    INSERT INTO viajes (
                        slug, titulo, subtitulo, fecha_texto, aereos_texto,
                        incluye, imagen_portada, imagenes, orden
                    )
                    VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s, %s::jsonb, %s)
                    """,
                    (
                        v["slug"],
                        v["titulo"],
                        v["subtitulo"],
                        v["fecha_texto"],
                        v["aereos_texto"],
                        json.dumps(v["incluye"]),
                        v["imagen_portada"],
                        json.dumps(v["imagenes"]),
                        v["orden"],
                    ),
                )
        else:
            for v in viajes_demo:
                cur.execute(
                    """
                    UPDATE viajes
                    SET slug = %s,
                        imagen_portada = %s,
                        imagenes = %s::jsonb,
                        orden = %s
                    WHERE titulo = %s
                    """,
                    (
                        v["slug"],
                        v["imagen_portada"],
                        json.dumps(v["imagenes"]),
                        v["orden"],
                        v["titulo"],
                    ),
                )


def purge_datos_viejos() -> None:
    """Retención acotada: memoria de chat y eventos de métricas."""
    with get_cursor() as cur:
        cur.execute(
            "DELETE FROM chat_mensajes WHERE fecha < NOW() - make_interval(days => %s)",
            (settings.chat_memoria_dias,),
        )
        cur.execute("DELETE FROM agente_eventos WHERE fecha < NOW() - INTERVAL '180 days'")


def bootstrap_db() -> None:
    ensure_schema()
    ensure_seed_passwords()
    ensure_guia_and_viajes_seed()
    purge_datos_viejos()
