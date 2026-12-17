-- =====================================================================
-- PRAKTIKUM M14 — Catat endpoint layanan OGC ke katalog metadata
-- Ganti http://localhost:8080/geoserver bila GeoServer kelompok Anda berbeda.
-- =====================================================================
UPDATE dataset_metadata m SET
  layanan_wms = 'http://localhost:8080/geoserver/iig/wms?service=WMS&version=1.3.0&request=GetCapabilities&layers=iig:' || x.layer,
  layanan_wfs = CASE WHEN x.wfs THEN
                'http://localhost:8080/geoserver/iig/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=iig:' || x.layer || '&outputFormat=application/json'
                END
FROM (VALUES ('DS02','batas_kecamatan',true), ('DS03','jalan',true), ('DS04','sungai',true),
             ('DS05','sekolah',true), ('DS06','fasilitas_kesehatan',true), ('DS07','zona_bahaya',true),
             ('DS08','tutupan_lahan',true), ('DS09','dem_pulau_latihan',false)) AS x(id, layer, wfs)
WHERE m.dataset_id = x.id;

UPDATE dataset_metadata SET layanan_wfs =
  'http://localhost:8080/geoserver/iig/wcs?service=WCS&version=2.0.1&request=DescribeCoverage&coverageId=iig__dem_pulau_latihan'
WHERE dataset_id = 'DS09';   -- raster: layanan unduh berupa WCS, bukan WFS

SELECT dataset_id, judul, layanan_wms IS NOT NULL AS ada_wms, layanan_wfs IS NOT NULL AS ada_wfs
FROM dataset_metadata ORDER BY 1;
