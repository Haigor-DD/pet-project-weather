-- Очистка (на случай повторного запуска)
TRUNCATE TABLE dds.dim_city RESTART IDENTITY CASCADE;

-- Вставка городов Кузбасса (английские названия для OpenWeather)
INSERT INTO dds.dim_city (city_name) VALUES
('Kemerovo'),
('Novokuznetsk'),
('Mezhdurechensk'),
('Prokopyevsk'),
('Leninsk-Kuznetsky'),
('Kiselyovsk'),
('Yurga'),
('Belovo'),
('Anzhero-Sudzhensk'),
('Tashtagol'),
('Osinniki'),
('Myski'),
('Topki'),
('Polysayevo'),
('Kaltan'),
('Mariinsk'),
('Tayga');