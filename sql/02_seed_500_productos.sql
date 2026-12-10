-- =====================================================================
-- Carga semilla de 500 productos de golosinas en Bolivianos (Bs.)
-- Demuestra cumplimiento de RNF-01 (soporte para al menos 500 productos)
-- Script idempotente: puede ejecutarse varias veces sin duplicar datos.
-- =====================================================================

-- 1) 20 golosinas destacadas iniciales (incluye casos con stock bajo y agotado para Caja Negra)
INSERT INTO productos (nombre, precio, stock, activo) VALUES
('Chocolate El Ceibo Leche 50g', 8.50, 45, TRUE),
('Chocolate Breick Almendras 45g', 7.00, 30, TRUE),
('Chocolate Para Ti Amargo 60g', 12.00, 25, TRUE),
('Bon o Bon Clásico Unidad', 2.50, 120, TRUE),
('Bon o Bon Blanco Unidad', 2.50, 95, TRUE),
('Galletas Mabel''s Wafer Chocolate', 5.00, 60, TRUE),
('Galletas Mabel''s Cracker Familiar', 6.50, 40, TRUE),
('Galletas Ferrari María Clásica', 4.50, 55, TRUE),
('Gomitas Mogul Ositos 80g', 6.00, 50, TRUE),
('Gomitas Mogul Dientes 80g', 6.00, 42, TRUE),
('Chupete Pico Dulce Tradicional', 1.50, 150, TRUE),
('Chupete Chupa Chups Fresa', 3.00, 80, TRUE),
('Caramelos Halls Mentol Barra', 4.00, 70, TRUE),
('Caramelos Mentos Menta Rollo', 5.50, 65, TRUE),
('Chicle Bubbaloo Tutti Frutti', 1.00, 200, TRUE),
('Alfajor Arcor Triple Chocolate', 7.50, 35, TRUE),
('Oblea Nik Fresa 70g', 4.00, 5, TRUE),      -- Stock bajo (ideal para TC-08)
('Turrón de Maní Artesanal 40g', 3.50, 2, TRUE), -- Stock bajo (ideal para TC-11)
('Malvaviscos Marshmallow 100g', 9.00, 20, TRUE),
('Chocolate Sublime Clásico 30g', 5.00, 0, TRUE) -- Agotado (visible en KPI Agotados)
ON CONFLICT DO NOTHING;

-- 2) Completar automáticamente hasta 500 golosinas variadas (480 productos adicionales)
INSERT INTO productos (nombre, precio, stock, activo)
SELECT
    (ARRAY[
        'Caramelo', 'Chupete', 'Gomita', 'Chocolate', 'Galleta',
        'Oblea', 'Chicle', 'Alfajor', 'Turrón', 'Bombón',
        'Malvavisco', 'Pastilla', 'Barrita', 'Grajea', 'Regaliz', 'Mazapán'
    ])[((g - 1) % 16) + 1]
    || ' ' ||
    (ARRAY[
        'Fresa', 'Menta', 'Chocolate', 'Vainilla', 'Limón',
        'Naranja', 'Uva', 'Sandía', 'Manzana Verde', 'Frambuesa',
        'Caramelo', 'Coco', 'Maracuyá', 'Mora', 'Café'
    ])[(((g - 1) / 16) % 15) + 1]
    || ' ' ||
    (ARRAY['Mini', 'Clásico', 'Maxi', 'Pack x6', 'Familiar'])[(((g - 1) / 240) % 5) + 1]
    || ' #' || LPAD((g + 20)::text, 3, '0') AS nombre,
    ROUND((1.50 + ((g * 7) % 28) * 0.50)::numeric, 2) AS precio,
    CASE
        WHEN g % 40 = 0 THEN 0
        WHEN g % 15 = 0 THEN 3
        ELSE 15 + ((g * 13) % 85)
    END AS stock,
    TRUE AS activo
FROM generate_series(1, 480) AS g
ON CONFLICT DO NOTHING;
