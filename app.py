"""SIGMA Geoportal Kota Malang | Infrastruktur Informasi Geospasial, ITS.
Simpan bersama db.py. Tidak memerlukan perubahan skema PostgreSQL/PostGIS.
"""
from html import escape
from urllib.parse import urlsplit, urlunsplit
from ipaddress import ip_address
import inspect
import logging
import uuid
import json
import math
import os
import re
import requests

import folium
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from sqlalchemy.exc import SQLAlchemyError, ProgrammingError
from streamlit_folium import st_folium
from db import df, gdf

st.set_page_config(page_title="SIGMA | Geoportal Kota Malang", page_icon="🗺️", layout="wide")
PUSAT = (-7.96660, 112.63260)
LIME, CYAN, RED = "#a5d9f9", "#52d9fa", "#ff7867"
LEVELS = {"SD": "#53d9f8", "SMP": "#c4f65e", "SMA": "#ff9569", "SMK": "#f6c85f", "Universitas": "#8b7cff", "Lainnya": "#daabff"}
FASILITAS = {"Sekolah": CYAN, "Faskes": RED}
NAV = ["Peta & Filter", "Radius Layanan", "Keterpaparan Bahaya",
       "Tutupan Lahan", "Ringkasan Kecamatan", "Katalog Metadata", "Cari Universitas"]
SQL_KEC = """
SELECT kode_kec, nama_kec, ST_Transform(geom,4326) AS geom
FROM kecamatan ORDER BY nama_kec"""
SQL_TOTAL = """
SELECT (SELECT count(*) FROM sekolah) AS sekolah,
       (SELECT count(*) FROM fasilitas_kesehatan) AS faskes,
       (SELECT count(*) FROM kecamatan) AS kecamatan"""
SQL_SEK = """
SELECT s.id_sekolah, COALESCE(s.nama,'Tanpa nama') AS nama, s.jenjang,
       s.tingkat_asal, k.nama_kec, ST_Transform(s.geom,4326) AS geom
FROM sekolah s JOIN kecamatan k ON ST_Intersects(k.geom,s.geom)
WHERE (CAST(:kode AS text) IS NULL OR k.kode_kec = CAST(:kode AS text))
  AND s.jenjang = ANY(CAST(:jenjang AS text[]))
ORDER BY s.nama, s.id_sekolah"""
SQL_RADIUS = """
SELECT kategori, nama, jenis, jarak_m, ST_Transform(geom,4326) AS geom
FROM fn_fasilitas_dalam_radius(:lon,:lat,:r) ORDER BY jarak_m, nama"""
SQL_MASALAH = """
SELECT DISTINCT COALESCE(NULLIF(BTRIM(permasalahan),''),'Tidak ada keterangan') AS masalah
FROM zona_bahaya ORDER BY masalah"""
SQL_ZONA = """
SELECT id, COALESCE(NULLIF(BTRIM(permasalahan),''),'Tidak ada keterangan') AS permasalahan,
       kecamatan, kelurahan, tahun, luas_ha, ST_Transform(geom,4326) AS geom
FROM zona_bahaya
WHERE COALESCE(NULLIF(BTRIM(permasalahan),''),'Tidak ada keterangan') = :masalah"""
SQL_PAPAR = """
SELECT kategori, nama, jenis, permasalahan, kode_kec, ST_Transform(geom,4326) AS geom
FROM fn_objek_terpapar(:masalah) ORDER BY kategori, nama"""
SQL_TL = """
SELECT nama_kec, kelas, luas_ha FROM v_tutupan_per_kecamatan ORDER BY nama_kec, kelas"""
SQL_SAWAH = """
WITH sawah AS (
    SELECT ST_Union(ST_Transform(geom,32749)) AS geom FROM tutupan_lahan WHERE kelas='Sawah'
), sungai AS (
    SELECT ST_Union(ST_Buffer(ST_Transform(geom,32749),:jarak)) AS geom FROM tutupan_lahan
    WHERE kelas='Badan Sungai'
)
SELECT ST_Area(sawah.geom)/10000.0 AS luas_sawah_ha,
       ST_Area(ST_Intersection(sawah.geom,sungai.geom))/10000.0 AS dekat_air_ha
FROM sawah, sungai WHERE sawah.geom IS NOT NULL AND sungai.geom IS NOT NULL"""
SQL_RINGKAS = """
SELECT kode_kec, nama_kec, luas_km2, jumlah_penduduk, kepadatan_jiwa_km2,
       jumlah_sekolah, jumlah_faskes, penduduk_per_faskes, ST_Transform(geom,4326) AS geom
FROM v_ringkasan_kecamatan ORDER BY nama_kec"""
SQL_META = "SELECT * FROM dataset_metadata ORDER BY dataset_id"

def angka(x, desimal=0):
    if pd.isna(x):
        return "—"
    return f"{x:,.{desimal}f}".translate(str.maketrans(".,", ",."))

def bersih(x):
    return "—" if pd.isna(x) or not str(x).strip() else str(x).strip()

def html(x):
    return escape(bersih(x), quote=True)

from pathlib import Path
from base64 import b64encode

@st.cache_data(show_spinner=False)
def panorama(path, modified):
    return b64encode(Path(path).read_bytes()).decode("ascii")

LOGO = """<img class="ml-mark city-emblem" alt="Lambang Kota Malang" width="44" height="44" src="https://upload.wikimedia.org/wikipedia/commons/c/cf/Seal_of_Malang_City_%28Logo_Kota_Malang%29.svg">"""

STYLE_HOME = """
<style>
[data-testid=stAppViewContainer]:has(.ml-hero) [data-testid=stHeader],
[data-testid=stApp]:has(.ml-hero) [data-testid=stHeader]{display:none}
.stMainBlockContainer:has(.ml-hero){max-width:none!important;padding:0!important;margin:0!important}
[data-testid=stMain]:has(.ml-hero){overflow-x:hidden}
[data-testid=stApp]:has(.ml-hero){background:#1d374c}
.stMainBlockContainer:has(.ml-hero) [data-testid=stVerticalBlock]{gap:0}
.ml-hero,.ml-hero *{box-sizing:border-box}
.ml-hero{
 --edge:clamp(32px,5vw,96px);
 width:100%;min-height:100vh;min-height:100svh;display:flex;flex-direction:column;
 justify-content:space-between;isolation:isolate;position:relative;overflow:hidden;
 background-color:#28465e;background-position:45% 8%;background-size:cover;background-repeat:no-repeat;
 padding:clamp(26px,4.6vh,62px) var(--edge) clamp(40px,6.4vh,90px);gap:80px;
 font-family:"Source Sans 3","Source Sans Pro",Arial,sans-serif;color:#fff;text-align:left;
 -webkit-font-smoothing:antialiased;
}
.ml-hero:before{content:"";position:absolute;inset:0;z-index:-1;
 background:linear-gradient(180deg,rgba(13,32,49,.32),transparent 24%,transparent 44%,rgba(9,29,45,.19) 59%,rgba(6,25,43,.81) 100%),
 linear-gradient(58deg,rgba(10,28,44,.35),transparent 49%)}
.ml-top,.ml-base,.ml-brand,.ml-exp,.ml-signal,.ml-loc,.ml-head,.ml-arrow{display:flex;align-items:center}
.ml-top,.ml-base,.ml-head{justify-content:space-between}
.ml-brand{gap:11px;font:700 24px/1 Arial,sans-serif;letter-spacing:3px;text-shadow:0 1px 6px #142c4138}
.ml-hero .ml-brand .ml-mark{width:38px;height:38px}
.ml-top{position:relative;z-index:4}
.ml-hero details{position:relative;color:white;font-size:15px}
.ml-hero summary{display:flex;align-items:center;gap:9px;cursor:pointer;padding:10px 18px;border-radius:70px;
 background:#18314348;border:1px solid #ffffff80;color:white;font-weight:500;line-height:1.3;
 backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px)}
.ml-hero summary::-webkit-details-marker{display:none}
.ml-hero summary:hover{background:#142d4599}
.ml-hero details[open] summary .ml-plus{transform:rotate(45deg)}
.ml-note{position:absolute;top:calc(100% + 14px);right:0;width:min(340px,86vw);
 padding:22px 23px;background:#132b40f5;border:1px solid #ffffff4a;border-radius:20px;
 box-shadow:0 16px 55px #07162333;line-height:1.5;font-size:15px}
.ml-note strong{display:block;margin-bottom:9px;font-size:18px}
.ml-note small{display:block;margin-top:14px;opacity:.87;font-size:13px}
.ml-base{align-items:flex-end;gap:4vw}
.ml-title{padding-bottom:clamp(18px,3vh,48px)}
.ml-loc{gap:11px;font:600 clamp(10px,.87vw,14px)/1.4 Arial,sans-serif;letter-spacing:.29em;
 text-transform:uppercase;text-shadow:0 2px 8px #0615216e;margin-bottom:19px}
.ml-loc i{width:4px;height:4px;border-radius:50%;background:white}
.ml-hero h1{font-family:Arial,Helvetica,sans-serif;font-weight:700;letter-spacing:-.044em;line-height:.96;
 font-size:clamp(61px,8.0vw,166px);margin:0;padding:0;color:#fff;text-shadow:0 3px 35px #0b203639}
.ml-hero h1 span{display:block;white-space:nowrap}
.ml-panel{flex:0 0 auto;width:clamp(333px,29.5vw,480px);padding:clamp(24px,2.1vw,40px);
 border-radius:clamp(23px,2vw,34px);border:1px solid #ffffff61;overflow:hidden;
 background:linear-gradient(145deg,rgba(228,238,248,.25),rgba(160,189,212,.09)),rgba(16,39,62,.33);
 backdrop-filter:blur(25px) saturate(115%);-webkit-backdrop-filter:blur(25px) saturate(115%);
 box-shadow:inset 0 1px 1px #ffffff47,0 18px 65px #04192b22;
 text-shadow:0 1px 9px #0e233644}
.ml-head{font:600 clamp(10px,.77vw,13px)/1.3 Arial,sans-serif;text-transform:uppercase;letter-spacing:.19em}
.ml-head .ml-needle{width:23px;height:23px}
.ml-num{font:300 clamp(68px,6.6vw,110px)/1.05 "Source Sans 3","Source Sans Pro",Arial,sans-serif;letter-spacing:-.065em;margin:10px 0 1px}
.ml-label{font-size:clamp(19px,1.5vw,25px);font-weight:600;line-height:1.3;letter-spacing:-.02em}
.ml-list{font-size:clamp(14px,1.07vw,18px);line-height:1.48;color:#f4f7fa;margin-top:7px;text-wrap:balance}
.ml-grid{border-top:1px solid #ffffff52;display:grid;grid-template-columns:1.1fr 1fr .84fr;gap:12px;
 margin-top:clamp(20px,2vw,34px);padding-top:clamp(16px,1.4vw,25px)}
.ml-grid span{display:block;letter-spacing:.12em;text-transform:uppercase;font:600 clamp(10px,.74vw,13px)/1.3 Arial,sans-serif;color:#edf4f9}
.ml-grid b{display:block;margin-top:6px;font-size:clamp(19px,1.45vw,24px);line-height:1.2;font-weight:600}
.ml-hero a.ml-exp,.ml-hero a.ml-exp:visited{border:1px solid #ffffff91;background:#ffffff0e;color:#fff;text-decoration:none;
 height:clamp(48px,3.8vw,60px);justify-content:center;gap:14px;line-height:1.3;
 border-radius:50px;margin-top:clamp(20px,1.6vw,32px);font-size:clamp(16px,1.18vw,20px);font-weight:600;
 transition:background .18s,color .18s}
.ml-hero a.ml-exp:hover{color:#142b40;background:#fff;text-shadow:none}
.ml-hero a.ml-exp:hover img{filter:brightness(.18)}
.ml-hero a:focus-visible,.ml-hero summary:focus-visible{outline:3px solid white;outline-offset:5px}
/* 3D motion system: staged entrance, depth, and tactile hover interactions */
@keyframes sigma-home-3d{0%{opacity:0;transform:perspective(1500px) rotateX(13deg) rotateY(-2deg) translateY(42px) scale(.965);filter:blur(5px)}
 65%{opacity:1;transform:perspective(1500px) rotateX(-2deg) rotateY(0) translateY(-3px) scale(1.005);filter:blur(0)}
 100%{opacity:1;transform:perspective(1500px) rotateX(0) rotateY(0) translateY(0) scale(1);filter:blur(0)}}
@keyframes sigma-float-in{from{opacity:0;transform:perspective(900px) rotateX(18deg) translateY(24px)}to{opacity:1;transform:perspective(900px) rotateX(0) translateY(0)}}
.ml-hero{transform-style:preserve-3d;perspective:1400px;animation:sigma-home-3d 1.15s cubic-bezier(.18,.78,.22,1) both}
.ml-top{animation:sigma-float-in .85s .12s both}
.ml-title{transform:translateZ(32px);animation:sigma-float-in .95s .24s both}
.ml-panel{transform:translateZ(54px);animation:sigma-float-in 1s .38s both;transition:transform .45s cubic-bezier(.2,.8,.2,1),box-shadow .45s}
.ml-panel:hover{transform:perspective(900px) rotateY(-2deg) rotateX(2deg) translateZ(68px);box-shadow:inset 0 1px 1px #ffffff55,0 30px 85px #04192b55}
.ml-hero a.ml-exp{transform:translateZ(18px);transition:transform .35s cubic-bezier(.2,.8,.2,1),background .25s,color .25s,box-shadow .35s}
.ml-hero a.ml-exp:hover{transform:perspective(700px) rotateX(-5deg) translateY(-4px) translateZ(30px);box-shadow:0 14px 28px #06152155}
@media(max-width:940px) and (min-width:761px){
 .ml-hero{--edge:3.8vw}.ml-panel{width:310px;padding:22px}.ml-hero h1{font-size:7.5vw}.ml-base{gap:2vw}
}
@media(max-width:760px){
 .ml-hero{--edge:clamp(18px,5vw,33px);padding-top:calc(20px + env(safe-area-inset-top));padding-bottom:calc(22px + env(safe-area-inset-bottom));
 gap:clamp(130px,23svh,360px);background-size:auto 70%;background-position:42% top;background-color:#18324a}
 .ml-hero:before{background:linear-gradient(180deg,#0e2b435e,transparent 18%,#0b21361a 34%,#0d293f70 46%,#18324a 69%)}
 .ml-brand{font-size:18px;gap:7px;letter-spacing:2px}.ml-hero .ml-brand .ml-mark{width:30px;height:30px}
 .ml-hero summary{font-size:13px;padding:8px 13px;gap:6px}
 .ml-base{flex-direction:column;align-items:stretch;gap:24px}
 .ml-hero h1{font-size:clamp(45px,13.2vw,81px);line-height:.98}
 .ml-title{padding:0}.ml-loc{font-size:9px;letter-spacing:.24em;gap:8px;margin-bottom:13px}
 .ml-panel{width:100%;padding:20px 22px;border-radius:23px}
 .ml-num{font-size:60px;margin:5px 0 0;line-height:1.03}
 .ml-head{font-size:10px}.ml-head .ml-needle{width:20px;height:20px}
 .ml-label{font-size:18px}.ml-list{font-size:14px;line-height:1.4;margin-top:4px}
 .ml-grid{margin-top:16px;padding-top:14px;gap:6px}.ml-grid span{font-size:10px}.ml-grid b{margin-top:4px;font-size:18px}
 .ml-hero a.ml-exp{height:46px;margin-top:16px;font-size:15px}
}
@media(max-width:380px){.ml-hero{gap:16svh}.ml-panel{padding:16px 18px}.ml-base{gap:18px}}
@media(max-height:635px) and (min-width:761px){.ml-hero{padding-top:18px;padding-bottom:20px;gap:38px}.ml-panel{padding:20px}.ml-num{font-size:62px}}
/* Bright promotional treatment: clear city photo, airy whites, and civic blue accents. */
[data-testid=stApp]:has(.ml-hero){background:#edf5fb}
.ml-hero{color:#17324d;background-color:#e8f2f8}
.ml-hero:before{background:linear-gradient(180deg,rgba(244,250,255,.18),rgba(238,247,253,.10) 38%,rgba(238,247,253,.82) 100%),linear-gradient(58deg,rgba(255,255,255,.28),transparent 55%)}
.ml-hero .ml-brand,.ml-hero details,.ml-hero summary{color:#17324d;text-shadow:none}
.ml-hero summary{background:rgba(255,255,255,.78);border:1px solid rgba(255,255,255,.95);box-shadow:0 8px 25px #244b681c}
.ml-hero summary:hover{background:#fff}
.ml-note{background:rgba(255,255,255,.96);border:1px solid #d9e7f1;color:#17324d;box-shadow:0 18px 48px #244b6826}
.ml-loc{color:#214e70;text-shadow:none}
.ml-loc i{background:#1685c4}
.ml-hero h1{color:#123d67;text-shadow:0 2px 18px #ffffff99}
.ml-hero h1 span{color:#087db8}
.ml-panel{background:linear-gradient(145deg,rgba(255,255,255,.92),rgba(238,247,253,.80));border:1px solid #ffffff;box-shadow:inset 0 1px 1px #fff,0 20px 60px #1e4d702b;color:#17324d;text-shadow:none}
.ml-list{color:#34546e}
.ml-grid{border-top:1px solid #cbdde9}
.ml-grid span{color:#55748b}
.ml-hero a.ml-exp,.ml-hero a.ml-exp:visited{background:#176eaa;color:#fff;border-color:#176eaa;box-shadow:0 8px 20px #176eaa33}
.ml-hero a.ml-exp:hover{background:#0d568e;color:#fff}
.ml-hero a.ml-exp:hover img{filter:none}
.ml-hero a.ml-exp:focus-visible,.ml-hero summary:focus-visible{outline-color:#1685c4}
</style>"""

def beranda(total):
    path = Path(__file__).resolve().parent / "assets" / "malang.webp"
    bg = ""
    if path.is_file():
        bg = "background-image:url(data:image/webp;base64," + panorama(str(path),path.stat().st_mtime_ns) + ")"
    kota = df("SELECT nama_kec FROM kecamatan ORDER BY nama_kec")
    nama = [html(n) for n in kota.nama_kec]
    daftar = " · ".join(nama)
    if len(nama) == 5:
        daftar = " · ".join(nama[:3]) + "<br>" + " · ".join(nama[3:])
    jumlah = df("SELECT count(*) AS jumlah FROM dataset_metadata").iloc[0]["jumlah"]
    st.html(STYLE_HOME + f"""
    <div class="ml-hero" style="{bg}">
      <div class="ml-top">
        <div class="ml-brand">{LOGO}SIGMA</div>
        <details>
          <summary>Tentang SIGMA <img class="ml-plus" alt="" width="16" height="16" src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgdmlld0JveD0iMCAwIDE2IDE2IiBmaWxsPSJub25lIiBzdHJva2U9IiNmZmYiIHN0cm9rZS13aWR0aD0iMS42IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0iTTIgOGgxMk04IDJ2MTIiLz48L3N2Zz4="></summary>
          <div class="ml-note"><strong>SIGMA · Geoportal Kota Malang</strong>
          Platform informasi geospasial untuk mengeksplorasi persebaran fasilitas pendidikan, perguruan tinggi, fasilitas kesehatan, dan jaringan jalan. SIGMA juga menyediakan analisis radius layanan, keterpaparan zona bahaya, tutupan lahan, serta visualisasi peta interaktif 2D dan 3D pada lima kecamatan di Kota Malang.
          <small>Proyek Infrastruktur Informasi Geospasial<br>Program Studi Teknik Geomatika · Institut Teknologi Sepuluh Nopember</small>
          </div>
        </details>
      </div>
      <div class="ml-base">
        <div class="ml-title">
          <div class="ml-loc">Jawa Timur <i></i> Indonesia</div>
          <h1>Geoportal <span>Kota Malang</span></h1>
        </div>
        <section class="ml-panel" aria-label="Ringkasan Kota Malang">
          <div class="ml-head">Cakupan wilayah
            <img class="ml-needle" alt="" width="23" height="23" src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjEuMzUiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48Y2lyY2xlIGN4PSIxMiIgY3k9IjEyIiByPSIxMCIvPjxwYXRoIGQ9Im0xNi41IDcuNS0yLjggNi4yLTYuMiAyLjggMi44LTYuMnoiLz48cGF0aCBkPSJtMTAuMyAxMC4zIDMuNCAzLjQiLz48L3N2Zz4=">
          </div>
          <div class="ml-num">{angka(total['kecamatan'])}</div>
          <div class="ml-label">Kecamatan</div>
          <div class="ml-list">{daftar}</div>
          <div class="ml-grid">
            <div><span>Sekolah</span><b>{angka(total['sekolah'])}</b></div>
            <div><span>Faskes</span><b>{angka(total['faskes'])}</b></div>
            <div><span>Dataset</span><b>{angka(jumlah)}</b></div>
          </div>
          <a class="ml-exp" href="?view=peta" target="_self">Jelajahi peta
            <img class="ml-next" alt="" width="20" height="20" src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjIwIiBoZWlnaHQ9IjIwIiBmaWxsPSJub25lIiBzdHJva2U9IiNmZmYiIHN0cm9rZS13aWR0aD0iMS43IiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNNCAxMmgxNm0tNy03IDcgNy03IDciLz48L3N2Zz4=">
          </a>
          <a class="ml-exp" href="?view=3d" target="_self" style="margin-top:10px;background:rgba(82,217,250,.16);border-color:#8ce8ff">Jelajahi mode 3D ↗</a>
        </section>
      </div>
    </div>""")


def latar_global():
    """Tema terang promosi dengan panorama Kota Malang dan panel glass putih."""
    path = Path(__file__).resolve().parent / "assets" / "malang.webp"
    if not path.is_file():
        return
    foto = "data:image/webp;base64," + panorama(str(path), path.stat().st_mtime_ns)
    st.html(f"""
    <style>
    [data-testid="stAppViewContainer"] {{
      background:
        linear-gradient(115deg,rgba(247,251,255,.88),rgba(238,247,255,.76) 48%,rgba(255,255,255,.84)),
        url("{foto}") center 42% / cover fixed no-repeat !important;
      color:#17324d !important;
    }}
    [data-testid="stAppViewContainer"]::before {{
      content:"";position:fixed;inset:0;z-index:0;pointer-events:none;
      background:linear-gradient(180deg,rgba(255,255,255,.18),rgba(226,240,250,.46));
    }}
    [data-testid="stMain"],[data-testid="stMainBlockContainer"] {{
      background:transparent !important;position:relative;z-index:1;color:#17324d !important;
    }}
    [data-testid="stMain"] [data-testid="stMarkdownContainer"],
    [data-testid="stMain"] [data-testid="stWidgetLabel"],
    [data-testid="stMain"] label,
    [data-testid="stMain"] p,
    [data-testid="stMain"] h1,
    [data-testid="stMain"] h2,
    [data-testid="stMain"] h3,
    [data-testid="stMain"] [data-testid="stCaptionContainer"] {{
      color:#17324d;
    }}
    .stMainBlockContainer:has(.sg-head) {{
      background:rgba(255,255,255,.66);border:1px solid rgba(255,255,255,.82);
      border-radius:24px;padding:1.35rem 2rem 2rem;
      box-shadow:0 22px 65px rgba(35,75,108,.13);
      backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
    }}
    .sg-head {{background:rgba(255,255,255,.76);border:1px solid rgba(255,255,255,.95);
      border-radius:18px;padding:15px 20px;margin-bottom:15px;color:#17324d;
      box-shadow:0 10px 32px rgba(35,75,108,.10);backdrop-filter:blur(18px);}}
    .sg-head h1,.sg-head h2,.sg-head h3,.sg-head small,.sg-head a {{color:#17324d!important}}
    /* Keep Streamlit's fixed top toolbar from covering the dashboard header. */
    [data-testid="stHeader"] {{
      background:rgba(245,250,255,.94)!important;
      border-bottom:1px solid rgba(190,211,228,.7);
      box-shadow:0 3px 16px rgba(30,70,100,.07);
      z-index:1000!important;
    }}
    [data-testid="stHeader"] button,
    [data-testid="stHeader"] svg {{color:#24445f!important;fill:#24445f}}
    .stMainBlockContainer:has(.sg-head) {{
      padding-top:3.5rem!important;
      scroll-margin-top:4.5rem;
    }}
    [data-testid="stTabs"] [role="tablist"] {{
      background:rgba(255,255,255,.78);border:1px solid #d7e5ef;
      border-radius:14px;padding:5px 10px;backdrop-filter:blur(12px);
    }}
    [data-testid="stTabs"] button,[data-testid="stTabs"] button p {{color:#24445f!important}}
    [data-testid="stTabs"] button[aria-selected="true"] {{
      background:#e5f3ff;border-radius:10px;
    }}
    [data-testid="stSelectbox"]>div>div,[data-testid="stTextInput"]>div>div,
    [data-testid="stMultiSelect"]>div>div,[data-testid="stNumberInput"]>div>div {{
      background:rgba(255,255,255,.94)!important;
      border-color:#c7d9e8!important;color:#17324d!important;
      box-shadow:0 3px 12px rgba(35,75,108,.05);
    }}
    [data-testid="stSelectbox"] input,[data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input {{color:#17324d!important}}
    [data-testid="stDataFrame"],[data-testid="stTable"] {{
      background:rgba(255,255,255,.9);border-radius:12px;
    }}
    /* Global table styling: bright, readable, premium */
    [data-testid="stDataFrame"],[data-testid="stTable"] {{
      --gdg-bg-cell:#ffffff;
      --gdg-bg-cell-medium:#f6fbff;
      --gdg-bg-header:#e8f4fc;
      --gdg-bg-header-has-focus:#d9edfb;
      --gdg-text-dark:#173b58;
      --gdg-text-medium:#45647d;
      --gdg-text-light:#6e879b;
      --gdg-border-color:#d8e6f0;
      --gdg-accent-color:#168bd2;
      background:linear-gradient(180deg,#ffffff 0%,#f8fcff 100%)!important;
      color:#173b58!important;border:1px solid #d8e6f0!important;
      border-radius:15px!important;box-shadow:0 9px 26px rgba(24,72,108,.09)!important;
      overflow:hidden!important;
    }}
    [data-testid="stDataFrame"] [class*="glide"],[data-testid="stDataFrame"] canvas {{
      border-radius:11px!important;
    }}
    [data-testid="stTable"] table {{
      width:100%!important;border-collapse:separate!important;border-spacing:0!important;
      color:#173b58!important;background:#fff!important;font-size:13px!important;
    }}
    [data-testid="stTable"] thead th {{
      color:#124a70!important;background:linear-gradient(180deg,#eaf6fd,#dceefa)!important;
      font-weight:750!important;border-bottom:1px solid #c8deed!important;
      padding:12px 13px!important;white-space:nowrap!important;
    }}
    [data-testid="stTable"] tbody tr:nth-child(even) td {{background:#f3f9fd!important}}
    [data-testid="stTable"] tbody tr:nth-child(odd) td {{background:#fff!important}}
    [data-testid="stTable"] tbody td {{
      color:#294b66!important;border-bottom:1px solid #e4edf4!important;
      padding:10px 13px!important;vertical-align:middle!important;
    }}
    [data-testid="stTable"] tbody tr:hover td {{background:#e8f5fd!important}}
    [data-testid="stDataFrame"] [role="columnheader"] {{
      color:#124a70!important;font-weight:750!important;
    }}
    [data-testid="stButton"] button,[data-testid="stDownloadButton"] button {{
      background:linear-gradient(135deg,#1769aa,#258bc7)!important;color:#fff!important;
      border:1px solid #1769aa!important;border-radius:11px!important;
      box-shadow:0 7px 18px rgba(23,105,170,.18);
      transition:transform .22s ease,box-shadow .22s ease;
    }}
    [data-testid="stButton"] button:hover,[data-testid="stDownloadButton"] button:hover {{
      transform:translateY(-2px);box-shadow:0 11px 24px rgba(23,105,170,.24);
    }}
    [data-testid="stAlert"] {{background:rgba(255,255,255,.88);color:#17324d}}
    @media(max-width:800px) {{
      .stMainBlockContainer:has(.sg-head){{padding:1rem .8rem 1.4rem;border-radius:0}}
      .sg-head{{padding:12px}}
    }}
    </style>
    """)


def judul(total):
    latar_global()
    st.html("""
    <style>
    .stMainBlockContainer{max-width:1630px;padding:4.25rem 3.2vw 2rem;}
    .sg-head{display:flex;align-items:center;justify-content:space-between;gap:16px;
      padding:9px 0 21px;border-bottom:1px solid #87969a49;flex-wrap:wrap;}
    .sg-brand,.sg-stats,.sg-brand>div{display:flex;align-items:center;}
    .sg-brand{gap:16px}
    a.sg-brand,a.sg-brand:visited{color:inherit;text-decoration:none;}
    a.sg-brand:hover{color:#addaff}
    a.sg-brand .ml-mark{width:38px;height:38px}
    .sg-home{border-left:1px solid #98abbd55;font-size:14px;margin-left:8px;padding:6px 0 6px 20px;}
    .sg-brand>div{align-items:flex-start;flex-direction:column}
    .sg-brand h1{font:700 clamp(22px,2.2vw,32px)/1 Arial,sans-serif;
      letter-spacing:1.9px;padding:0;margin:0;color:inherit;}
    .city-emblem{display:block;flex:0 0 auto;object-fit:contain;
      filter:drop-shadow(0 4px 7px rgba(22,61,100,.18))}
    .ml-brand .city-emblem{width:48px;height:52px}
    .sg-brand .city-emblem{width:46px;height:48px}
    .sg-brand small,.sg-head small,.sg-kicker{font:600 11px/1.5 ui-monospace,monospace;
      letter-spacing:1.35px;text-transform:uppercase;opacity:.76;}
    .sg-brand small{margin-top:4px;}
    .sg-stats{gap:2.5vw;}
    .sg-stat{border-left:1px solid #87969a59;padding-left:2vw;display:flex;flex-direction:column;}
    .sg-stat b{font:700 27px/1.2 Arial,sans-serif;letter-spacing:-1px;font-variant-numeric:tabular-nums;}
    .sg-stat small{letter-spacing:.9px;}
    [data-testid=stTabs] [role=tablist]{gap:1.45vw;height:3.1rem}
    [data-testid=stTabs] [role=tab] p{font-size:.95rem;font-weight:600;}
    [data-testid=stTabs] [role=tabpanel]{padding-top:1.35rem}
    [data-testid=stMetricValue]{font-weight:680;letter-spacing:-1.25px}
    [data-testid=stMetricLabel] p{font-size:.88rem;opacity:.82}
    [data-testid=stMultiSelect] :is([data-baseweb=tag],[data-tag]){background:#304b61!important;color:#edf8ff!important}
    [data-testid=stMultiSelect] :is([data-baseweb=tag],[data-tag]) *{color:#edf8ff!important}
    .sg-city{font-size:16px;margin:0 0 0 9px;padding:6px 0 6px 22px;border-left:1px solid #87969a59;font-weight:600}
    @media(max-width:930px){.sg-city{display:none}}
    [data-testid=stDownloadButton] button{min-height:2.65rem}
    [data-testid=stExpander] summary p{font-size:.92rem}
    [data-testid=stCustomComponentV1],iframe[title*="folium"]{border-radius:13px}
    /* SIGMA visual refresh */
    @keyframes sg-enter{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:translateY(0)}}
    @keyframes sg-3d-page{0%{opacity:0;transform:perspective(1700px) rotateX(11deg) rotateY(-1.5deg) translateY(35px) scale(.978);filter:blur(4px)}
      72%{opacity:1;transform:perspective(1700px) rotateX(-1deg) rotateY(0) translateY(-2px) scale(1.002);filter:blur(0)}
      100%{opacity:1;transform:perspective(1700px) rotateX(0) rotateY(0) translateY(0) scale(1);filter:blur(0)}}
    @keyframes sg-3d-panel{from{opacity:0;transform:perspective(1200px) rotateX(16deg) translateY(22px) translateZ(-35px)}
      to{opacity:1;transform:perspective(1200px) rotateX(0) translateY(0) translateZ(0)}}
    .stMainBlockContainer:has(.sg-head){transform-style:preserve-3d;perspective:1700px;animation:sg-3d-page .95s cubic-bezier(.18,.78,.22,1) both}
    .sg-head{transform-style:preserve-3d;animation:sg-3d-panel .8s .08s both}
    [data-testid=stTabs] [role=tabpanel],.stMainBlockContainer:has(.sg-head) [data-testid=stVerticalBlockBorderWrapper],
    .stMainBlockContainer:has(.sg-head) [data-testid=stDataFrame],
    .stMainBlockContainer:has(.sg-head) [data-testid=stTable],
    .stMainBlockContainer:has(.sg-head) [data-testid=stCustomComponentV1],
    .stMainBlockContainer:has(.sg-head) iframe[title*="folium"]{
      transform-style:preserve-3d;transform-origin:50% 0;animation:sg-3d-panel .78s cubic-bezier(.2,.75,.25,1) both}
    [data-testid=stTabs] [role=tab][aria-selected=true]{transform:perspective(500px) translateZ(8px) rotateX(-2deg)}
    [data-testid=stTabs] button[role=tab]{transition:transform .32s cubic-bezier(.2,.8,.2,1),color .2s,background .2s}
    [data-testid=stTabs] button[role=tab]:hover{transform:perspective(500px) translateY(-3px) translateZ(10px) rotateX(-5deg)}
    .stMainBlockContainer:has(.sg-head) [data-testid=stMetric],
    .stMainBlockContainer:has(.sg-head) [data-testid=stExpander],
    .stMainBlockContainer:has(.sg-head) [data-testid=stPlotlyChart],
    .stMainBlockContainer:has(.sg-head) [data-testid=stVegaLiteChart]{
      transform-style:preserve-3d;transition:transform .38s cubic-bezier(.2,.8,.2,1),box-shadow .38s}
    .stMainBlockContainer:has(.sg-head) [data-testid=stMetric]:hover,
    .stMainBlockContainer:has(.sg-head) [data-testid=stExpander]:hover,
    .stMainBlockContainer:has(.sg-head) [data-testid=stPlotlyChart]:hover,
    .stMainBlockContainer:has(.sg-head) [data-testid=stVegaLiteChart]:hover{
      transform:perspective(900px) rotateX(2deg) rotateY(-1deg) translateY(-5px) translateZ(12px);box-shadow:0 18px 36px #102d4320}
    .stMainBlockContainer:has(.sg-head) [data-testid=stButton] button,
    .stMainBlockContainer:has(.sg-head) [data-testid=stDownloadButton] button,
    .stMainBlockContainer:has(.sg-head) [data-testid=stLinkButton] a{
      transform-style:preserve-3d;transition:transform .28s cubic-bezier(.2,.8,.2,1),box-shadow .28s}
    .stMainBlockContainer:has(.sg-head) [data-testid=stButton] button:hover,
    .stMainBlockContainer:has(.sg-head) [data-testid=stDownloadButton] button:hover,
    .stMainBlockContainer:has(.sg-head) [data-testid=stLinkButton] a:hover{
      transform:perspective(500px) rotateX(-7deg) translateY(-3px) translateZ(9px);box-shadow:0 12px 24px #102d4330}
    .sg-3d-head{animation:sg-3d-panel .8s both}
    .sg-3d-head h2{transform:translateZ(15px)}
    @media(prefers-reduced-motion:reduce){
      *,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;scroll-behavior:auto!important}
    }
    .sg-brand .ml-mark{width:44px;height:44px;object-fit:contain;filter:drop-shadow(0 5px 10px #0002);transition:transform .3s ease}
    .sg-brand:hover .ml-mark{transform:rotate(-7deg) scale(1.07)}
    .sg-brand h1{letter-spacing:2.8px!important}
    [data-testid=stMetric]{transition:transform .22s ease,box-shadow .22s ease}
    [data-testid=stMetric]:hover{transform:translateY(-3px)}
    [data-testid=stTabs] button[role=tab]{transition:color .2s ease,background .2s ease}
    [data-testid=stTabs] button[role=tab][aria-selected=true]{text-shadow:0 0 18px rgba(82,217,250,.24)}
    [data-testid=stButton] button,[data-testid=stDownloadButton] button{transition:transform .18s ease,box-shadow .18s ease}
    [data-testid=stButton] button:hover,[data-testid=stDownloadButton] button:hover{transform:translateY(-2px);box-shadow:0 8px 22px #102d4320}
    [data-testid=stCustomComponentV1],iframe[title*="folium"]{border:1px solid #8ca3ad55;box-shadow:0 14px 38px #122c3b16;transition:box-shadow .25s ease}
    [data-testid=stCustomComponentV1]:hover,iframe[title*="folium"]:hover{box-shadow:0 18px 48px #122c3b24}
    @media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;transition-duration:.01ms!important;scroll-behavior:auto!important}}
    .sg-key{display:flex;flex-wrap:wrap;gap:7px 18px;align-items:center;font-size:.84rem}
    .sg-key span,.sg-bar-label{display:flex;align-items:center;gap:7px}
    .sg-key i,.sg-bar-label i{height:10px;width:10px;display:inline-block;
      border-radius:50%;box-shadow:0 0 0 1px #6b788450}
    .sg-bar-label{font-size:14px;margin-top:9px;}
    .sg-bar-label b{margin-left:auto;font-variant-numeric:tabular-nums}
    .sg-track{height:5px;background:#87969a30;border-radius:4px;margin-top:6px;overflow:hidden}
    .sg-track div{height:100%;border-radius:4px}
    .sg-sub{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;}
    .sg-sub b{font-size:1.25rem;letter-spacing:-.45px}
    .sg-foot{border-top:1px solid #87969a42;margin-top:1rem;padding:1.2rem 0 0;opacity:.7;font-size:.83rem}

    /* University finder: premium discovery workspace */
    .uni-hero{position:relative;overflow:hidden;padding:30px 32px;border-radius:24px;
      background:radial-gradient(circle at 88% 18%,rgba(96,194,231,.30),transparent 27%),
      linear-gradient(120deg,#103d64 0%,#176c9d 58%,#3b9fbe 100%);
      color:#fff;box-shadow:0 18px 42px rgba(18,70,108,.20);margin:8px 0 20px}
    .uni-eyebrow{font-size:11px;letter-spacing:2.2px;text-transform:uppercase;font-weight:800;color:#bceaff}
    .uni-title{font-size:clamp(26px,3vw,39px);font-weight:800;letter-spacing:-1.2px;line-height:1.12;margin:9px 0}
    .uni-desc{font-size:14px;line-height:1.7;color:#e2f4ff;max-width:720px}
    .uni-chip{display:inline-block;padding:7px 11px;margin:14px 6px 0 0;border:1px solid #ffffff45;
      border-radius:30px;background:#ffffff16;color:#f4fbff;font-size:11px;font-weight:650}
    .uni-result{padding:13px 14px;border:1px solid #dce8f1;border-radius:14px;background:#fff;
      margin:8px 0;box-shadow:0 5px 17px #163e5b0a}
    .uni-result-name{font-size:14px;font-weight:750;color:#153d5d;line-height:1.4}
    .uni-result-meta{font-size:11px;color:#71869a;margin-top:5px;line-height:1.5}
    .uni-section{font-size:17px;font-weight:800;color:#173e5e;letter-spacing:-.3px;margin:8px 0}
    [data-testid="stForm"]:has(input[aria-label="Nama universitas atau kata kunci"]){
      background:#fff;border:1px solid #dce8f1;border-radius:18px;padding:18px 20px;
      box-shadow:0 10px 28px #163e5b0c}
    [data-testid="stForm"] button[kind="primary"],
    [data-testid="stFormSubmitButton"] button{
      background:linear-gradient(110deg,#38bdf8 0%,#0ea5e9 52%,#0284c7 100%)!important;
      background-color:#0ea5e9!important;color:#fff!important;
      border:1px solid #38bdf8!important;border-radius:13px!important;
      font-weight:800!important;letter-spacing:.15px!important;
      box-shadow:0 8px 24px rgba(14,165,233,.34)!important;
      transition:transform .2s ease,box-shadow .2s ease,filter .2s ease!important}
    [data-testid="stForm"] button[kind="primary"]:hover,
    [data-testid="stFormSubmitButton"] button:hover{
      background:linear-gradient(110deg,#0ea5e9 0%,#0284c7 55%,#0369a1 100%)!important;
      transform:translateY(-2px);
      box-shadow:0 12px 28px rgba(14,165,233,.44)!important;filter:brightness(1.04)}
    [data-testid="stForm"] button[kind="primary"] *,
    [data-testid="stFormSubmitButton"] button *{color:#fff!important;fill:#fff!important}
    @media(max-width:800px){.uni-hero{padding:22px 20px;border-radius:18px}.uni-title{font-size:27px}}

    /* SIGMA Signature Edition: polished civic-tech / premium enterprise interface */
    :root{--sg-ink:#102d49;--sg-muted:#60778d;--sg-blue:#1266a5;--sg-cyan:#42b8dc;--sg-line:#dce7f0;--sg-surface:rgba(255,255,255,.88)}
    [data-testid="stAppViewContainer"]{background-color:#edf4fa}
    .stMainBlockContainer:has(.sg-head){max-width:1740px!important;padding-left:clamp(18px,3.2vw,58px)!important;padding-right:clamp(18px,3.2vw,58px)!important}
    .stMainBlockContainer:has(.sg-head) [data-testid="stVerticalBlock"]{gap:1.05rem}
    .sg-head{position:relative;isolation:isolate;padding:18px 22px!important;border:1px solid rgba(255,255,255,.9)!important;
      border-radius:22px!important;background:linear-gradient(115deg,rgba(255,255,255,.97),rgba(238,247,253,.91))!important;
      box-shadow:0 16px 48px rgba(22,65,99,.12),inset 0 1px 0 #fff!important}
    .sg-head:after{content:"";position:absolute;z-index:-1;left:0;top:18%;bottom:18%;width:4px;border-radius:0 5px 5px 0;
      background:linear-gradient(180deg,#35b7df,#1767a5)}
    .sg-brand h1{color:#123b60!important;font-size:clamp(24px,2vw,34px)!important;letter-spacing:3.4px!important}
    .sg-brand small{color:#5e7890!important;letter-spacing:2px!important}
    .sg-home{color:#37627f!important;border-color:#d8e5ef!important}
    .sg-stats{gap:clamp(14px,2vw,34px)!important}
    .sg-stat{min-width:92px;border-left:1px solid #d8e4ed!important;padding-left:clamp(12px,1.4vw,23px)!important}
    .sg-stat b{font-size:clamp(23px,2vw,31px)!important;color:#123b60}
    .sg-stat small{color:#71879a!important;font-size:10px!important;letter-spacing:1.25px!important}
    .sg-head>a[href*="view=3d"]{background:linear-gradient(135deg,#145b91,#1689bd)!important;
      box-shadow:0 8px 20px rgba(19,104,160,.22);transition:transform .25s,box-shadow .25s}
    .sg-head>a[href*="view=3d"]:hover{transform:translateY(-3px);box-shadow:0 13px 26px rgba(19,104,160,.3)}
    /* Navigation tabs: separated, softly outlined premium pills */
    [data-testid="stTabs"] [role="tablist"]{
      display:flex!important;align-items:center!important;flex-wrap:wrap!important;
      gap:10px!important;height:auto!important;padding:9px 11px!important;
      border:1px solid #dce8f1!important;border-radius:18px!important;
      background:rgba(255,255,255,.94)!important;
      box-shadow:0 7px 22px rgba(28,72,105,.075),inset 0 1px 0 #fff!important;
    }
    [data-testid="stTabs"] button[role="tab"]{
      flex:0 0 auto!important;min-height:39px!important;
      margin:0!important;padding:8px 15px!important;
      border:1px solid #dce7f0!important;border-radius:12px!important;
      background:linear-gradient(180deg,#fff 0%,#f7fbfe 100%)!important;
      box-shadow:0 2px 6px rgba(30,75,110,.045)!important;
      transition:all .22s ease!important;
    }
    [data-testid="stTabs"] button[role="tab"]:hover{
      border-color:#a9cce3!important;background:#f0f8fe!important;
      box-shadow:0 5px 13px rgba(28,92,139,.11)!important;
      transform:translateY(-2px)!important;
    }
    [data-testid="stTabs"] button[role="tab"]:focus-visible{
      outline:2px solid #65b5e5!important;outline-offset:2px!important;
    }
    [data-testid="stTabs"] button[role="tab"] p{font-size:13px!important;font-weight:650!important;color:#49657c!important}
    [data-testid="stTabs"] button[role="tab"][aria-selected="true"]{background:linear-gradient(135deg,#e4f3fc,#f5fbff)!important;
      box-shadow:inset 0 0 0 1px #b8dced,0 4px 12px #1c6b9b12!important}
    [data-testid="stTabs"] button[role="tab"][aria-selected="true"] p{color:#075b91!important}
    [data-testid="stTabs"] [role="tabpanel"]{padding-top:1.45rem!important}
    [data-testid="stMetric"],[data-testid="stPlotlyChart"],[data-testid="stVegaLiteChart"],
    [data-testid="stDataFrame"],[data-testid="stTable"],[data-testid="stExpander"]{
      border:1px solid rgba(210,225,237,.9);border-radius:17px;background:rgba(255,255,255,.83);
      box-shadow:0 8px 25px rgba(29,69,100,.055);padding:12px}
    [data-testid="stMetric"]{padding:17px 19px!important}
    [data-testid="stMetricLabel"] p{color:#688198!important;font-weight:600}
    [data-testid="stMetricValue"]{color:#123b60!important;font-size:clamp(25px,2.4vw,35px)!important}
    [data-testid="stWidgetLabel"] p,label{color:#294c68!important;font-weight:600}
    [data-testid="stSelectbox"]>div>div,[data-testid="stTextInput"]>div>div,
    [data-testid="stMultiSelect"]>div>div,[data-testid="stNumberInput"]>div>div{
      border-radius:12px!important;border:1px solid #d3e1ec!important;background:#fff!important}
    [data-testid="stDataFrame"]{padding:7px!important;overflow:hidden}
    [data-testid="stCustomComponentV1"],iframe[title*="folium"]{
      border:1px solid #d5e3ed!important;border-radius:19px!important;
      box-shadow:0 15px 38px rgba(20,57,85,.13)!important;overflow:hidden}
    [data-testid="stButton"] button,[data-testid="stDownloadButton"] button,[data-testid="stLinkButton"] a{
      border-radius:12px!important;font-weight:650!important;letter-spacing:.1px}
    .sg-sub{padding:2px 0 9px;border-bottom:1px solid #d9e5ee;margin-bottom:8px}
    .sg-sub b{color:#123b60;font-size:1.3rem!important;letter-spacing:-.5px}
    .sg-kicker{color:#6b8499!important}
    .sg-key{padding:9px 12px;border-radius:12px;background:#fff;border:1px solid #e0eaf1;color:#46627a}
    .sg-bar-label{color:#34536d}
    .sg-track{height:7px;background:#e5edf3}
    [data-testid="stExpander"] summary{font-weight:650;color:#244a67}
    [data-testid="stAlert"]{border-radius:14px!important;border:1px solid #dce8f1!important}
    .sg-foot{color:#627b90;letter-spacing:.15px}
    @media(max-width:800px){
      .sg-head{border-radius:16px!important;padding:14px!important}
      .sg-stat{min-width:0}
      [data-testid="stTabs"] [role="tablist"]{overflow-x:auto;flex-wrap:nowrap}
      [data-testid="stTabs"] button[role="tab"]{white-space:nowrap}
      [data-testid="stMetric"]{padding:13px!important}
    }
    @media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
    @media(max-width:800px){
      .stMainBlockContainer{padding:3.6rem 1rem 1.5rem}
      .sg-stats{width:100%;justify-content:space-between;gap:12px}
      .sg-head{padding-bottom:13px;gap:19px}
      .sg-brand{gap:10px}.sg-home{padding-left:12px}
      .sg-stat{padding:0;border:none}.sg-stat b{font-size:21px}
      .sg-stat small{font-size:10px;letter-spacing:.35px}
      [data-testid=stTabs] [role=tablist]{gap:19px}
      [data-testid=stTabs] [role=tab] p{font-size:.9rem}
      [data-testid=stTabs] [role=tabpanel]{padding-top:1rem}
    }
    </style>""")
    stats="".join(f'<div class="sg-stat"><b>{angka(total[k])}</b><small>{label}</small></div>'
                  for k,label in [('kecamatan','Kecamatan'),('sekolah','Sekolah'),('faskes','Faskes')])
    sedang_3d = st.query_params.get("view", "beranda") == "3d"
    tautan_mode = "?view=peta" if sedang_3d else "?view=3d"
    label_mode = "← Mode 2D" if sedang_3d else "Mode 3D ↗"
    aria_mode = "Kembali ke peta dua dimensi" if sedang_3d else "Buka eksplorasi tiga dimensi"
    st.html(f"""<div class="sg-head"><a class="sg-brand" href="?view=beranda" target="_self" aria-label="Kembali ke beranda SIGMA">{LOGO}
       <div><h1>SIGMA</h1><small>Kota Malang</small></div><span class="sg-home">← Beranda</span></a>
       <div class="sg-stats" aria-label="Total Kota Malang">{stats}</div>
       <a href="{tautan_mode}" target="_self" aria-label="{aria_mode}" style="padding:10px 17px;border-radius:999px;background:linear-gradient(135deg,#1676ad,#20a4ce);color:#fff;text-decoration:none;font-weight:700;box-shadow:0 5px 16px #1676ad30">{label_mode}</a></div>""")

def sub(nama, detail=""):
    st.html(f'<div class="sg-sub"><b>{html(nama)}</b><span class="sg-kicker">{escape(detail)}</span></div>')

def legenda(warna):
    items = "".join(f'<span><i style="background:{c}"></i>{html(label)}</span>' for label,c in warna.items())
    st.html('<div class="sg-key">'+items+'</div>')

def legenda_simbol():
    items = """
      <span><i class="sg-symbol sg-hazard"></i>Zona bahaya</span>
      <span><i class="sg-symbol sg-school">S</i>Sekolah</span>
      <span><i class="sg-symbol sg-health">+</i>Fasilitas kesehatan</span>
    """
    st.html("""<style>
      .sg-symbol{width:18px;height:18px;display:inline-flex;align-items:center;justify-content:center;
        font:800 11px/1 Arial,sans-serif;font-style:normal;border:2px solid #fff;
        box-shadow:0 1px 4px #18344b55;vertical-align:middle;margin-right:7px}
      .sg-school{border-radius:50%;background:#20b9dc;color:#073b53}
      .sg-health{border-radius:5px;background:#e85e69;color:#fff;font-size:15px}
      .sg-hazard{border-radius:50%;background:#ffad42}
      .sg-key{display:flex;align-items:center;gap:18px;flex-wrap:wrap}
      .sg-key span{display:inline-flex;align-items:center;color:#536b80;font-size:12px}
    </style><div class="sg-key">""" + items + "</div>")



def batang(data, warna):
    total = sum(data.values())
    bar = ""
    for nama, count in data.items():
        color=warna.get(nama, "#b0b9c0")
        pct=100*count/total if total else 0
        bar+=f'<div class="sg-bar-label"><i style="background:{color}"></i>{html(nama)}<b>{angka(count)}</b></div>'
        bar+=f'<div class="sg-track"><div style="width:{pct:.3f}%;background:{color}"></div></div>'
    if bar:
        st.html('<div>'+bar+'</div>')


def grafik_tutupan_animasi(piv):
    """Grafik batang berkelompok dengan animasi masuk saat pertama dirender."""
    palet = {
        "Hutan Kota": "#16a085",
        "Permukiman": "#2878d0",
        "Sawah": "#efa93a",
    }
    kelas = list(piv.columns)
    kecamatan = [str(x) for x in piv.index]
    nilai = [[float(piv.loc[k, j]) for j in kelas] for k in piv.index]
    maksimum = max((v for baris in nilai for v in baris), default=0) or 1
    batas = max(1, int((maksimum * 1.12 + 99) // 100) * 100)
    ticks = [batas * i / 4 for i in range(5)]
    warna = {k: palet.get(k, "#8b78c9") for k in kelas}

    grid = "".join(
        f'<div class="sigma-chart-gridline" style="bottom:{t/batas*100:.2f}%">'
        f'<span>{t:,.0f}</span></div>' for t in ticks
    )
    groups = ""
    for i, nama in enumerate(kecamatan):
        bars = ""
        for j, kelas_nama in enumerate(kelas):
            v = nilai[i][j]
            tinggi = max(0, v / batas * 100)
            color = warna[kelas_nama]
            delay = 0.12 + (i * len(kelas) + j) * 0.075
            bars += (
                f'<div class="sigma-chart-bar-wrap" title="{html(kelas_nama)}: {v:,.1f} ha">'
                f'<div class="sigma-chart-bar" style="--bar-height:{tinggi:.3f}%;'
                f'--bar-color:{color};--bar-delay:{delay:.2f}s"></div></div>'
            )
        groups += (
            f'<div class="sigma-chart-group"><div class="sigma-chart-bars">{bars}</div>'
            f'<div class="sigma-chart-xlabel">{html(nama)}</div></div>'
        )
    legend = "".join(
        f'<span><i style="background:{warna[k]}"></i>{html(k)}</span>' for k in kelas
    )
    st.html(f"""
    <style>
      .sigma-chart-card{{background:linear-gradient(180deg,#fff 0%,#f7fbff 100%);
        border:1px solid #dce7f0;border-radius:16px;padding:18px 18px 12px;
        box-shadow:0 8px 24px rgba(31,65,94,.08);color:#29445d}}
      .sigma-chart-title{{font-size:13px;font-weight:700;color:#34536e;margin-bottom:12px}}
      .sigma-chart-plot{{height:260px;position:relative;padding:8px 8px 0 48px;
        border-bottom:1px solid #d7e2eb;display:flex;align-items:stretch}}
      .sigma-chart-gridline{{position:absolute;left:48px;right:4px;border-top:1px solid #e7eef4;
        z-index:0;height:0}}
      .sigma-chart-gridline span{{position:absolute;right:calc(100% + 10px);top:-8px;
        font-size:10px;color:#8294a5;white-space:nowrap}}
      .sigma-chart-groups{{position:relative;z-index:1;display:flex;align-items:stretch;
        justify-content:space-around;width:100%;gap:8px}}
      .sigma-chart-group{{flex:1;min-width:0;display:flex;flex-direction:column;justify-content:flex-end}}
      .sigma-chart-bars{{height:100%;display:flex;align-items:flex-end;justify-content:center;gap:5px}}
      .sigma-chart-bar-wrap{{height:100%;width:min(24px,28%);display:flex;align-items:flex-end}}
      .sigma-chart-bar{{width:100%;height:var(--bar-height);min-height:0;border-radius:5px 5px 0 0;
        background:var(--bar-color);transform:scaleY(0);transform-origin:bottom;
        animation:sigmaBarRise .85s cubic-bezier(.2,.75,.25,1) forwards;
        animation-delay:var(--bar-delay);box-shadow:0 2px 5px rgba(30,60,90,.12)}}
      .sigma-chart-xlabel{{height:34px;padding-top:8px;text-align:center;font-size:10px;
        color:#61788d;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
      .sigma-chart-legend{{display:flex;justify-content:center;gap:18px;flex-wrap:wrap;
        padding:8px 0 2px;font-size:11px;color:#61788d}}
      .sigma-chart-legend span{{display:flex;align-items:center;gap:6px}}
      .sigma-chart-legend i{{width:10px;height:10px;border-radius:3px;display:inline-block}}
      @keyframes sigmaBarRise{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
      @media(prefers-reduced-motion:reduce){{.sigma-chart-bar{{animation:none;transform:scaleY(1)}}}}
    </style>
    <div class="sigma-chart-card">
      <div class="sigma-chart-title">Perbandingan luas tutupan lahan per kecamatan</div>
      <div class="sigma-chart-plot">{grid}<div class="sigma-chart-groups">{groups}</div></div>
      <div class="sigma-chart-legend">{legend}</div>
    </div>
    """)


def atribut(data):
    return pd.DataFrame(data.drop(columns=["geom"], errors="ignore"))

def csv_bytes(data):
    out=atribut(data).copy()
    for col in out.select_dtypes(include=["object","string"]).columns:
        out[col]=out[col].map(lambda v: "'"+v if isinstance(v,str) and re.match(r"^\s*[=+@-]",v) else v)
    return out.to_csv(index=False).encode("utf-8-sig")

def geo_bytes(data):
    out=data.copy()
    if out.crs is not None:
        out=out.to_crs(4326)
    elif not out.empty:
        # Semua kueri spasial di atas mengembalikan ST_Transform(...,4326).
        out=out.set_crs(4326)
    return out.to_json(drop_id=True,ensure_ascii=False,default=str).encode("utf-8")

def lebar(widget):
    # Kompatibel dengan Streamlit lama maupun yang memakai width="stretch".
    return {"width":"stretch"} if "width" in inspect.signature(widget).parameters and "width" in inspect.signature(st.download_button).parameters else {"use_container_width":True}

def unduh(data, nama):
    if data.empty:
        return
    for area,ext,payload,mime in zip(st.columns(2),["csv","geojson"],
            [csv_bytes(data),geo_bytes(data)],["text/csv","application/geo+json"]):
        area.download_button("GeoJSON" if ext=="geojson" else "CSV",payload,
                  nama+"."+ext,mime,key=nama+ext,icon=":material/download:",
                  on_click="ignore",**lebar(st.download_button))

def tabel(data, judul_tabel):
    with st.expander(judul_tabel+" · "+angka(len(data))):
        st.dataframe(atribut(data), hide_index=True, **lebar(st.dataframe))

def fitur(data):
    return json.loads(geo_bytes(data))

def batas_peta(m,geo):
    if not geo.empty:
        x,y,X,Y=geo.total_bounds
        if all(math.isfinite(v) for v in (x,y,X,Y)):
            m.fit_bounds([[y,x],[Y,X]],padding=(20,20),max_zoom=16)

def peta(kec, kode=None, garis=True):
    m=folium.Map(location=PUSAT,zoom_start=11,tiles=None,control_scale=True,
                 prefer_canvas=True, min_zoom=3, max_zoom=19)
    m.get_root().header.add_child(folium.Element("""<style>
    .leaflet-container{background:#eaf1f5!important}
    .leaflet-tile-container img{font-size:0}
    .sigma-malam{filter:invert(100%) hue-rotate(180deg) brightness(96%) contrast(87%) saturate(55%)}
    .sigma-point{background:transparent;border:0}
    .sigma-point svg{display:block;filter:drop-shadow(0 2px 3px rgba(15,35,55,.38));transition:transform .18s ease}
    .sigma-point:hover svg{transform:translateY(-3px) scale(1.12)}
    .leaflet-control-layers,.leaflet-popup-content,.leaflet-tooltip{font:13px/1.45 Arial,sans-serif}
    </style>"""))
    folium.TileLayer("OpenStreetMap",name="Peta Jalan · Standar",show=True,max_zoom=19,
                     attr="© OpenStreetMap contributors").add_to(m)
    folium.TileLayer("OpenStreetMap",name="Peta Jalan · Gelap",class_name="sigma-malam",show=False,max_zoom=19,
                     attr="© OpenStreetMap contributors").add_to(m)
    folium.TileLayer(tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                     attr="Tiles © Esri — Source: Esri, Maxar, Earthstar Geographics, and the GIS User Community",
                     name="Satelit · Esri World Imagery",overlay=False,control=True,show=False,max_zoom=19).add_to(m)
    folium.TileLayer(tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
                     attr="Tiles © Esri",name="Topografi · Esri",overlay=False,control=True,show=False,max_zoom=19).add_to(m)
    folium.TileLayer(tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Elevation/World_Hillshade/MapServer/tile/{z}/{y}/{x}",
                     attr="Tiles © Esri",name="Relief / Hillshade",overlay=True,control=True,show=False,opacity=0.55,max_zoom=16).add_to(m)
    if garis and kec is not None and not kec.empty:
        def style(f):
            aktif=kode is not None and f["properties"]["kode_kec"]==kode
            return {
                "color":"#ffe08a" if aktif else "#45e6ff",
                "weight":4.2 if aktif else 3.0,
                "opacity":1.0,
                "fillColor":"#ffe08a" if aktif else "#28c9ed",
                "fillOpacity":.19 if aktif else .045,
                "lineCap":"round",
                "lineJoin":"round"
            }
        def highlight(f):
            return {"color":"#ffffff","weight":5.2,"opacity":1.0,
                    "fillColor":"#7cecff","fillOpacity":.16}
        folium.GeoJson(fitur(kec),name="Batas kecamatan · tegas",style_function=style,
             highlight_function=highlight,
             tooltip=folium.GeoJsonTooltip(fields=["nama_kec"],aliases=["Kecamatan"],
                                           sticky=True)).add_to(m)
    return m

def titik(m,data,warna,kolom,fields):
    if data.empty:
        return
    objek=fitur(data)
    keys=list(fields)
    for f in objek["features"]:
        props=f["properties"]
        for k in keys:
            props[k]=html(props.get(k)).replace("`","&#96;").replace("$","&#36;")
    # Marker sekolah dibedakan berdasarkan jenjang agar mudah dikenali di peta.
    if kolom == "jenjang":
        for level in sorted(data[kolom].dropna().astype(str).unique()):
            subset = data[data[kolom].astype(str) == level]
            fitur_level = fitur(subset)
            warna_level = LEVELS.get(level, "#64748b")
            label_level = {"Universitas":"PT","Lainnya":"Lain"}.get(level, level)
            marker_html = f"""
            <div style="width:19px;height:19px;border-radius:7px 7px 7px 2px;
                transform:rotate(-45deg);background:{warna_level};
                border:1.5px solid #fff;box-shadow:0 1px 4px #17324d55;
                display:flex;align-items:center;justify-content:center;">
              <span style="transform:rotate(45deg);font:800 6.5px/1 Arial,sans-serif;
                  color:#17324d;letter-spacing:-.2px;">{label_level}</span>
            </div>"""
            icon_level = folium.DivIcon(
                html=marker_html, icon_size=(19,19), icon_anchor=(9,17),
                class_name="sigma-school-marker"
            )
            folium.GeoJson(
                fitur_level,
                name=f"Sekolah · {level}",
                marker=folium.Marker(icon=icon_level),
                highlight_function=lambda f:{"weight":2,"color":"#1685c4"},
                tooltip=folium.GeoJsonTooltip(fields=keys,aliases=list(fields.values())),
                popup=folium.GeoJsonPopup(fields=keys,aliases=list(fields.values()))
            ).add_to(m)
    elif kolom == "kategori":
        # Simbol khusus pada peta keterpaparan: akademik untuk sekolah, palang untuk faskes.
        simbol = {
            "Sekolah": ("#20b9dc", "S", "circle"),
            "Faskes": ("#e85e69", "+", "rounded"),
        }
        for kategori in sorted(data[kolom].dropna().astype(str).unique()):
            subset = data[data[kolom].astype(str) == kategori]
            warna_simbol, glyph, bentuk = simbol.get(kategori, ("#64748b", "•", "circle"))
            radius = "50%" if bentuk == "circle" else "7px"
            marker_html = f"""<div style="width:27px;height:27px;border-radius:{radius};
                background:{warna_simbol};border:2px solid #fff;
                box-shadow:0 2px 7px #17324d77;display:flex;align-items:center;
                justify-content:center;color:#fff;font:900 17px/1 Arial,sans-serif;">{glyph}</div>"""
            icon_kategori = folium.DivIcon(
                html=marker_html, icon_size=(27,27), icon_anchor=(13,13),
                class_name="sigma-exposure-marker"
            )
            folium.GeoJson(
                fitur(subset), name=kategori,
                marker=folium.Marker(icon=icon_kategori),
                highlight_function=lambda f:{"weight":2,"color":"#1685c4"},
                tooltip=folium.GeoJsonTooltip(fields=keys,aliases=list(fields.values())),
                popup=folium.GeoJsonPopup(fields=keys,aliases=list(fields.values()))
            ).add_to(m)
    else:
        # Pin SIGMA untuk layer fasilitas lainnya.
        pin_svg = """<div class="sigma-point"><svg width="23" height="30" viewBox="0 0 160 210" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <path d="M80 4C37 4 5 37 5 80c0 55 75 126 75 126s75-71 75-126C155 37 123 4 80 4Z" fill="#FFBF00" stroke="#fff" stroke-width="7"/>
          <circle cx="80" cy="80" r="55" fill="#244A9B"/>
          <path d="m80 43 34 18-34 18-34-18 34-18Z" fill="#FFBF00"/>
          <path d="m48 91 32 17 32-17-32 30-32-30Z" fill="#fff"/>
          <path d="m54 111 26 14 26-14-26 25-26-25Z" fill="#fff"/>
        </svg></div>"""
        pin_icon = folium.DivIcon(html=pin_svg, icon_size=(23,30), icon_anchor=(11,29), class_name="sigma-point-icon")
        folium.GeoJson(objek,name="Lokasi fasilitas",marker=folium.Marker(icon=pin_icon),
                  highlight_function=lambda f:{"weight":2,"color":"#1685c4"},
                  tooltip=folium.GeoJsonTooltip(fields=keys,aliases=list(fields.values())),
                  popup=folium.GeoJsonPopup(fields=keys,aliases=list(fields.values()))).add_to(m)


def tampil(m,key,klik=False):
    folium.LayerControl(position="topright",collapsed=True).add_to(m)
    return st_folium(m,key=key,height=510,use_container_width=True,
                     returned_objects=["last_clicked"] if klik else [])

def sekolah(kec):
    kiri,kanan=st.columns([1,2.7],gap="large")
    with kiri:
        sub("Sebaran sekolah")
        pilih=st.selectbox("Kecamatan",["Semua kecamatan"]+kec.nama_kec.tolist(),key="wilayah")
        pilih_kec=kec if pilih=="Semua kecamatan" else kec[kec.nama_kec==pilih]
        kode=None if pilih=="Semua kecamatan" else str(pilih_kec.iloc[0].kode_kec)
        opsi=df("SELECT DISTINCT jenjang FROM sekolah WHERE jenjang IS NOT NULL ORDER BY jenjang").jenjang.tolist()
        # Tampilkan Universitas sebagai pilihan jenjang meskipun belum ada pada tabel sekolah.
        opsi=sorted(set(opsi) | {"Universitas"},key=lambda s:list(LEVELS).index(s) if s in LEVELS else 99)
        st.session_state.setdefault("jenjang",opsi)
        jenjang=st.multiselect("Jenjang",opsi,key="jenjang")
        cari=st.text_input("Cari sekolah atau universitas",placeholder="Ketik nama sekolah, kampus, atau universitas",key="cari").strip()
        params={"kode":kode,"jenjang":jenjang}
        data=gdf(SQL_SEK,params)
        if cari:
            data=data[data.nama.str.contains(cari,case=False,na=False,regex=False)]
        st.metric("Sekolah sesuai filter",angka(len(data)))
        if jenjang:
            batang({k:int((data.jenjang==k).sum()) for k in opsi if k in jenjang},LEVELS)
        if data.empty:
            st.info("Tidak ada hasil. Pilih jenjang atau ubah kata pencarian.")
        unduh(data,"sekolah_terfilter")
    with kanan:
        m=peta(kec,kode)
        titik(m,data,LEVELS,"jenjang",{"nama":"Sekolah","jenjang":"Jenjang",
                    "tingkat_asal":"Tingkat asal","nama_kec":"Kecamatan"})
        batas_peta(m,data if cari and len(data)>0 else pilih_kec)
        tampil(m,"sekolah")
        st.caption("Klik titik untuk detail sekolah. Gunakan ikon lapisan di kanan atas untuk mengganti peta dasar.")
    tabel(data,"Daftar sekolah")

@st.cache_data(ttl=3600,show_spinner=False)
def cari_universitas_osm(kata_kunci):
    """Cari perguruan tinggi di Kota Malang melalui OpenStreetMap Nominatim."""
    params = {
        "q": f"{kata_kunci} Kota Malang Jawa Timur Indonesia",
        "format": "jsonv2",
        "limit": 30,
        "addressdetails": 1,
        "countrycodes": "id",
        "viewbox": "112.55,-7.85,112.75,-8.05",
        "bounded": 1,
    }
    response = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params=params,
        headers={"User-Agent": "SIGMA-Geoportal-Malang/1.0 (academic GIS project)"},
        timeout=20,
    )
    response.raise_for_status()
    hasil = response.json()
    rows = []
    for item in hasil:
        try:
            lat, lon = float(item["lat"]), float(item["lon"])
        except (KeyError, TypeError, ValueError):
            continue
        alamat = item.get("address", {})
        rows.append({
            "nama": item.get("name") or item.get("display_name", "Universitas / Kampus"),
            "jenis": item.get("type") or item.get("class") or "Lokasi pendidikan",
            "alamat": item.get("display_name", ""),
            "latitude": lat,
            "longitude": lon,
            "osm_id": str(item.get("osm_type", "")) + "/" + str(item.get("osm_id", "")),
        })
    return pd.DataFrame(rows)


def universitas(kec=None):
    st.markdown("""
    <section class="uni-hero">
      <div class="uni-eyebrow">SIGMA · Campus discovery</div>
      <div class="uni-title">Temukan Kampus Impian<br>di Kota Malang</div>
      <div class="uni-desc">Jelajahi universitas, institut, sekolah tinggi, dan politeknik.
      Cari berdasarkan nama kampus, lalu lihat persebaran lokasinya langsung pada peta interaktif.</div>
      <span class="uni-chip">Pencarian lokasi</span>
      <span class="uni-chip">Peta interaktif</span>
      <span class="uni-chip">Data OpenStreetMap</span>
    </section>
    """, unsafe_allow_html=True)

    # Jangan isi kata kunci otomatis. Bersihkan nilai default lama agar kolom
    # pencarian langsung kosong saat pengguna membuka menu Cari Universitas.
    if st.session_state.get("kata_universitas") == "universitas":
        st.session_state["kata_universitas"] = ""

    with st.form("form_cari_universitas"):
        st.markdown('<div class="uni-section">Pencarian kampus</div>', unsafe_allow_html=True)
        kiri, kanan = st.columns([3, 1])
        with kiri:
            kata = st.text_input(
                "Nama universitas atau kata kunci",
                value=st.session_state.get("kata_universitas", ""),
                placeholder="Contoh: Universitas Brawijaya, Polinema, UIN",
                help="Cari nama kampus atau kategori seperti universitas, institut, dan politeknik.",
            ).strip()
        with kanan:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            cari = st.form_submit_button("Cari kampus", icon=":material/search:", use_container_width=True)

    if cari:
        if not kata:
            st.warning("Masukkan nama universitas atau kata kunci terlebih dahulu.")
            return
        try:
            with st.spinner("Menelusuri lokasi kampus di Kota Malang..."):
                hasil = cari_universitas_osm(kata)
            st.session_state["hasil_universitas"] = hasil
            st.session_state["kata_universitas"] = kata
        except requests.RequestException:
            st.info("Pencarian sedang tidak tersedia. Silakan coba kembali beberapa saat lagi.")
            return
        except (ValueError, TypeError):
            st.info("Hasil pencarian belum dapat diproses. Silakan coba kata kunci lain.")
            return

    hasil = st.session_state.get("hasil_universitas", pd.DataFrame())
    kata_aktif = st.session_state.get("kata_universitas", "")
    if hasil.empty:
        st.markdown(
            '<div class="uni-result"><div class="uni-result-name">Mulai dengan pencarian kampus</div>'
            '<div class="uni-result-meta">Contoh kata kunci: universitas, Universitas Brawijaya, '
            'Politeknik Negeri Malang, atau UIN Malang.</div></div>',
            unsafe_allow_html=True,
        )
        m = peta(kec)
        tampil(m, "universitas-kosong")
        st.caption("Sumber data: OpenStreetMap / Nominatim. Cakupan pencarian dibatasi pada Kota Malang.")
        return

    kiri, kanan = st.columns([1.05, 2.45], gap="large")
    with kiri:
        st.markdown('<div class="uni-section">Hasil pencarian</div>', unsafe_allow_html=True)
        met1, met2 = st.columns(2)
        met1.metric("Kampus ditemukan", angka(len(hasil)))
        met2.metric("Kata kunci", kata_aktif[:18] + ("…" if len(kata_aktif) > 18 else ""))
        st.caption("Pilih penanda pada peta untuk melihat detail lokasi.")
        for _, row in hasil.iterrows():
            nama = html(str(row["nama"]))
            jenis = html(str(row["jenis"]))
            alamat = html(str(row["alamat"]))
            st.markdown(
                f'<div class="uni-result"><div class="uni-result-name">'
                f'<span style="color:#2786b7">▰</span> {nama}</div>'
                f'<div class="uni-result-meta">{jenis}<br>{alamat[:190]}</div></div>',
                unsafe_allow_html=True,
            )
        st.download_button(
            "Unduh hasil pencarian (CSV)",
            hasil.drop(columns=["osm_id"], errors="ignore").to_csv(index=False).encode("utf-8-sig"),
            "universitas_kota_malang.csv",
            "text/csv",
            icon=":material/download:",
            on_click="ignore",
            use_container_width=True,
        )
    with kanan:
        st.markdown('<div class="uni-section">Peta persebaran kampus</div>', unsafe_allow_html=True)
        m = peta(kec)
        for _, row in hasil.iterrows():
            popup = (
                "<b>" + html(str(row["nama"])) + "</b><br>" +
                html(str(row["jenis"])) + "<br>" + html(str(row["alamat"]))
            )
            folium.Marker(
                [row["latitude"], row["longitude"]],
                tooltip=html(str(row["nama"])),
                popup=folium.Popup(popup, max_width=320),
                icon=folium.Icon(color="blue", icon="graduation-cap", prefix="fa"),
            ).add_to(m)
        batas_peta(m, kec) if kec is not None and not kec.empty else None
        x0, y0 = hasil.longitude.min(), hasil.latitude.min()
        x1, y1 = hasil.longitude.max(), hasil.latitude.max()
        if x0 == x1 and y0 == y1:
            m.location = [y0, x0]
            m.zoom_start = 15
        else:
            m.fit_bounds([[y0, x0], [y1, x1]], padding=(35, 35))
        tampil(m, "universitas-hasil")
    st.caption("Data lokasi bersumber dari OpenStreetMap. Kelengkapan nama, kategori, dan alamat mengikuti kontribusi pemetaan yang tersedia.");


def radius_layanan(kec):
    kiri,kanan=st.columns([1,2.7],gap="large")
    with kiri:
        sub("Radius layanan")
        st.caption("Klik peta untuk memindahkan pusat pencarian.")
        st.session_state.setdefault("radius",1500)
        radius=st.slider("Radius (meter)",250,5000,step=250,key="radius")
        if st.button("Kembali ke titik awal",icon=":material/my_location:"):
            st.session_state.pusat=PUSAT
            st.session_state.reset_id=st.session_state.get("reset_id",0)+1
        lat,lon=st.session_state.get("pusat",PUSAT)
        params={"lat":lat,"lon":lon,"r":radius}
        data=gdf(SQL_RADIUS,params)
        st.metric("Fasilitas dalam radius",angka(len(data)))
        batang({k:int((data.kategori==k).sum()) for k in FASILITAS},FASILITAS)
        st.caption(f"Pusat · {lat:.5f}, {lon:.5f} (WGS 84)")
        if data.empty:
            st.info("Belum ada fasilitas di area ini. Geser titik atau perbesar radius.")
        unduh(data,"fasilitas_dalam_radius")
    with kanan:
        m=peta(kec)
        folium.Circle([lat,lon],radius=radius,color=LIME,weight=2,fill=True,
                      fill_opacity=.08,dash_array="7 4").add_to(m)
        titik(m,data,FASILITAS,"kategori",{"nama":"Nama","kategori":"Kategori",
                            "jenis":"Jenis","jarak_m":"Jarak (m)"})
        folium.CircleMarker([lat,lon],radius=8,color="#182018",weight=3,
                            fill=True,fill_color=LIME,fill_opacity=1,tooltip="Pusat pencarian").add_to(m)
        delta=radius/109000
        m.fit_bounds([[lat-delta,lon-delta],[lat+delta,lon+delta]],padding=(26,26))
        out=tampil(m,"radius_"+str(st.session_state.get("reset_id",0)),True)
        click=(out or {}).get("last_clicked")
        if click:
            pos=tuple(round(click[k],7) for k in ("lat","lng"))
            if pos!=(lat,lon):
                if -9<pos[0]<-7 and 111<pos[1]<114:
                    st.session_state.pusat=pos
                    st.rerun()
                else:
                    st.warning("Pilih titik di sekitar Malang.")
        st.caption("Jarak dihitung dari titik pusat dalam garis lurus, bukan melalui jaringan jalan.")
    tabel(data,"Fasilitas berdasarkan jarak")

def bahaya(kec):
    opsi=df(SQL_MASALAH).masalah.tolist()
    if not opsi:
        st.info("Data zona belum tersedia.")
        return
    kiri,kanan=st.columns([1,2.7],gap="large")
    with kiri:
        sub("Keterpaparan bahaya")
        masalah=st.selectbox("Jenis permasalahan",opsi,key="masalah")
        params={"masalah":masalah}
        zona=gdf(SQL_ZONA,params)
        data=gdf(SQL_PAPAR,params)
        st.metric("Jumlah zona",angka(len(zona)))
        st.metric("Total luas zona",angka(zona.luas_ha.sum(min_count=1),2)+" ha")
        st.caption("Fasilitas yang beririsan dengan zona terpilih")
        batang({k:int((data.kategori==k).sum()) for k in FASILITAS},FASILITAS)
        unduh(data,"objek_terpapar")
    with kanan:
        m=peta(kec)
        if not zona.empty:
            folium.GeoJson(fitur(zona),name="Zona bahaya",
                style_function=lambda f:{"fillColor":"#ffad42","color":"#ffad42","weight":1.6,"fillOpacity":.34},
                tooltip=folium.GeoJsonTooltip(fields=["permasalahan","kecamatan","kelurahan","luas_ha"],
                        aliases=["Masalah","Kecamatan","Kelurahan","Luas (ha)"])).add_to(m)
        titik(m,data,FASILITAS,"kategori",{"nama":"Nama","kategori":"Kategori","jenis":"Jenis",
                        "permasalahan":"Masalah","kode_kec":"Kode kecamatan"})
        batas_peta(m,zona if len(zona) else kec)
        tampil(m,"bahaya")
        legenda_simbol()
    tabel(data,"Daftar objek terpapar")

def lahan(kec):
    total=df(SQL_TL)
    opsi=sorted(total.kelas.dropna().unique().tolist())
    default=[v for v in ["Sawah","Permukiman","Hutan Kota"] if v in opsi]
    a,b=st.columns([1.85,1],gap="large")
    with a:
        sub("Tutupan per kecamatan","Luas dalam hektare")
        st.session_state.setdefault("tutupan",default or opsi[:3])
        kelas=st.multiselect("Kelas tutupan lahan",opsi,key="tutupan")
        data=total[total.kelas.isin(kelas)]
        if data.empty:
            st.info("Pilih minimal satu kelas tutupan lahan.")
        else:
            piv=data.pivot_table(index="nama_kec",columns="kelas",values="luas_ha",
                                 aggfunc="sum",fill_value=0).rename_axis("Kecamatan")
            grafik_tutupan_animasi(piv)
            st.dataframe(piv.round(2),**lebar(st.dataframe))
            st.download_button("CSV kelas terpilih",csv_bytes(data),"tutupan_per_kecamatan.csv",
                               "text/csv",icon=":material/download:",on_click="ignore")
    with b:
        sub("Sawah di dekat sungai")
        st.session_state.setdefault("jarak",500)
        jarak=st.slider("Jarak maksimum dari badan sungai (m)",100,2000,step=100,key="jarak")
        hasil=df(SQL_SAWAH,{"jarak":jarak})
        if hasil.empty or hasil.iloc[0].isna().any() or hasil.iloc[0].luas_sawah_ha<=0:
            st.info("Data sawah atau badan sungai belum lengkap.")
        else:
            luas,dekat=map(float,hasil.iloc[0][["luas_sawah_ha","dekat_air_ha"]])
            pct=dekat/luas
            st.metric(f"Luas dalam jarak {angka(jarak)} m",angka(dekat,2)+" ha")
            st.progress(min(1.,max(0.,pct)))
            st.write(f"**{angka(pct*100,1)}%** dari {angka(luas,2)} ha sawah di Kota Malang.")
        st.caption("Analisis memakai zona penyangga poligon badan sungai untuk seluruh kota. Pilihan kelas pada grafik tidak mengubah hasil ini.")

def ringkasan(kec):
    data=gdf(SQL_RINGKAS)
    opsi={"Jumlah penduduk":"jumlah_penduduk","Kepadatan (jiwa/km²)":"kepadatan_jiwa_km2",
          "Jumlah sekolah":"jumlah_sekolah","Jumlah fasilitas kesehatan":"jumlah_faskes",
          "Penduduk per fasilitas kesehatan":"penduduk_per_faskes"}
    a,b=st.columns([1,2.7],gap="large")
    with a:
        sub("Profil kecamatan")
        label=st.selectbox("Indikator",list(opsi),key="indikator")
        col=opsi[label]
        nilai=pd.to_numeric(data[col],errors="coerce")
        if nilai.dropna().empty:
            st.info("Indikator ini belum memiliki data.")
            return
        low,high=nilai.min(),nilai.max()
        pal=["#154f69","#227d86","#3ab297","#8bd783","#d9fd64"]
        def scale(v):
            if pd.isna(v):
                return "#92989f"
            return pal[round((float(v)-low)*4/(high-low))] if high>low else pal[2]
        for i in nilai.sort_values(ascending=False,na_position="last").index:
            v=nilai[i]
            n=angka(v,1 if col in ("kepadatan_jiwa_km2","penduduk_per_faskes") else 0)
            st.html(f'<div class="sg-bar-label"><i style="background:{scale(v)}"></i>{html(data.loc[i,"nama_kec"])}<b>{n}</b></div>')
        st.caption("Warna semakin terang menunjukkan nilai yang lebih tinggi. Abu-abu berarti data kosong.")
        unduh(data,"ringkasan_kecamatan")
    with b:
        m=peta(kec,garis=False)
        gj=fitur(data)
        for f in gj["features"]:
            v=f["properties"][col]
            f["properties"]["warna"]=scale(float(v) if v is not None else None)
        folium.GeoJson(gj,name=label,style_function=lambda f:{"color":"#cbd8db","weight":1.2,
            "fillColor":f["properties"]["warna"],"fillOpacity":.83},
            tooltip=folium.GeoJsonTooltip(fields=["nama_kec",col],aliases=["Kecamatan",label])).add_to(m)
        batas_peta(m,data)
        tampil(m,"ringkas_"+col)
    st.caption("Kecukupan layanan kesehatan juga bergantung pada kapasitas setiap fasilitas dan kebutuhan penduduk.")
    tabel(data,"Tabel ringkasan kecamatan")

def layanan(raw):
    """Tampilkan hanya URL web publik. Tidak memanggil alamat yang tersimpan."""
    if pd.isna(raw) or not str(raw).strip():
        return "Belum tersedia"
    try:
        parsed=urlsplit(str(raw).strip())
        host=(parsed.hostname or "").lower().rstrip(".")
        if parsed.scheme not in ("http","https") or not host or parsed.username or parsed.password:
            return "Alamat perlu diperiksa"
        lokal=host=="localhost" or host.endswith((".localhost",".local",".internal"))
        try:
            lokal=lokal or not ip_address(host).is_global
        except ValueError:
            lokal=lokal or "." not in host
        if lokal:
            base=os.getenv("GEOSERVER_BASE_URL","").strip().rstrip("/")
            if not base or not parsed.path.startswith("/geoserver/"):
                return "Hanya tersedia di jaringan lokal"
            public=urlsplit(base)
            if public.scheme!="https" or not public.hostname or public.username or public.password or public.query or public.fragment:
                return "Periksa GEOSERVER_BASE_URL"
            return urlunsplit(("https",public.netloc,public.path+parsed.path[len("/geoserver"):],parsed.query,""))
        return parsed.geturl()
    except ValueError:
        return "Alamat perlu diperiksa"

def katalog(kec):
    meta=df(SQL_META).copy()
    if meta.empty:
        st.info("Belum ada metadata.")
        return
    for c in ("layanan_wms","layanan_wfs","layanan_wcs"):
        if c in meta:
            meta[c]=meta[c].map(layanan)
    sub("Katalog dataset",f"{len(meta)} dataset")
    a,b=st.columns([1.45,1],gap="large")
    with a:
        st.dataframe(meta[["dataset_id","judul","nama_tabel","tipe_geometri","tahun_data","lisensi"]],
                hide_index=True,**lebar(st.dataframe))
        st.download_button("CSV katalog",csv_bytes(meta),"katalog_sigma.csv","text/csv",
                           icon=":material/download:",on_click="ignore")
    with b:
        ops={r.dataset_id:f"{r.dataset_id} · {r.judul}" for r in meta.itertuples()}
        kode=st.selectbox("Pilih dataset",list(ops),format_func=ops.get,key="dataset")
        d=meta[meta.dataset_id==kode].iloc[0]
        st.write(bersih(d.get("abstrak")))
        fields={"produsen":"Produsen","kontak":"Kontak","tahun_data":"Tahun data",
                "tanggal_rilis":"Tanggal rilis","periode_pembaruan":"Pembaruan","crs_epsg":"CRS",
                "skala_resolusi":"Skala / resolusi","format_distribusi":"Format","kualitas_catatan":"Kualitas",
                "lisensi":"Lisensi","atribusi":"Atribusi","batasan_penggunaan":"Batasan"}
        detail={}
        for c,n in fields.items():
            val=bersih(d.get(c))
            if c in ("tahun_data","crs_epsg"):
                val=val.removesuffix(".0")
            detail[n]="EPSG:"+val if c=="crs_epsg" and val!="—" else val
        st.table(pd.DataFrame({"Elemen":list(detail),"Nilai":list(detail.values())}))
        for c in ("layanan_wms","layanan_wfs","layanan_wcs"):
            if c not in meta:
                continue
            url=d[c]
            nama=c[-3:].upper()
            if url.startswith(("http://","https://")):
                st.link_button("Buka "+nama,url,icon=":material/open_in_new:")
            else:
                st.caption(f"{nama} · {url}")
        payload=d.to_json(force_ascii=False,date_format="iso",indent=2)
        st.download_button("Metadata JSON",payload.encode("utf-8"),str(kode)+".json",
                           "application/json",icon=":material/download:",on_click="ignore")


def render_3d(kec):
    """Globe-to-city cinematic fly-in, lalu eksplorasi 3D Kota Malang."""
    geojson=fitur(kec) if kec is not None and not kec.empty else {"type":"FeatureCollection","features":[]}
    geojson_json=json.dumps(geojson,ensure_ascii=False).replace("</","<\\/")
    # Dissolve geometri lima kecamatan menjadi satu batas terluar Kota Malang.
    # Gunakan GeoJSON interface Shapely secara langsung agar tidak bergantung
    # pada assignment GeoDataFrame yang dapat gagal diam-diam.
    kota_geojson={"type":"FeatureCollection","features":[]}
    if kec is not None and not kec.empty:
        geometri_kota=kec.geometry.unary_union
        kota_geojson={
            "type":"FeatureCollection",
            "features":[{
                "type":"Feature",
                "properties":{"nama":"Batas Administrasi Kota Malang"},
                "geometry":geometri_kota.__geo_interface__
            }]
        }
    kota_json=json.dumps(kota_geojson,ensure_ascii=False).replace("</","<\\/")
    center=[PUSAT[1],PUSAT[0]]
    page=f"""
    <!doctype html><html lang="id"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <link href="https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.css" rel="stylesheet">
    <script src="https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.js"></script>
    <style>
      *{{box-sizing:border-box}}
      html,body{{margin:0;width:100%;height:100%;overflow:hidden;font-family:Inter,Arial,sans-serif;background:#071a2b}}
      #map{{position:absolute;inset:0}}
      .panel{{position:absolute;z-index:5;top:14px;left:14px;padding:13px 16px;border:1px solid #ffffff70;
        border-radius:16px;background:rgba(255,255,255,.91);color:#173b59;backdrop-filter:blur(16px);
        box-shadow:0 12px 32px #07152225;max-width:min(340px,calc(100vw - 58px))}}
      .panel b{{display:block;font-size:14px;letter-spacing:.08em}} .panel small{{display:block;color:#54738b;margin-top:5px;line-height:1.45}}
      .controls{{position:absolute;z-index:5;right:14px;top:14px;display:flex;flex-direction:column;gap:8px}}
      button{{border:1px solid #ffffff;background:rgba(255,255,255,.94);color:#174568;border-radius:11px;padding:10px 14px;
        cursor:pointer;font-weight:700;box-shadow:0 6px 20px #07152222;transition:transform .2s,background .2s}}
      button:hover{{transform:translateY(-2px);background:#eaf6ff}}
      .bottom{{position:absolute;z-index:5;bottom:14px;left:14px;right:14px;display:flex;justify-content:space-between;
        gap:10px;align-items:end;pointer-events:none}}
      .hint{{background:rgba(255,255,255,.91);color:#254c68;padding:9px 12px;border-radius:10px;font-size:11px;
        backdrop-filter:blur(10px);box-shadow:0 4px 18px #07152220}}
      .maplibregl-ctrl-group{{border-radius:10px!important;overflow:hidden}}
      .intro{{position:absolute;z-index:10;inset:0;display:flex;align-items:center;justify-content:center;
        flex-direction:column;gap:13px;text-align:center;color:#fff;pointer-events:none;
        background:radial-gradient(ellipse at center,rgba(7,24,42,.12),rgba(4,17,31,.35) 72%);
        opacity:1;transition:opacity 1s ease,visibility 1s ease}}
      .intro.done{{opacity:0;visibility:hidden}}
      .intro-kicker{{font-size:11px;letter-spacing:.28em;text-transform:uppercase;color:#c9eaff;font-weight:750}}
      .intro-title{{font-size:clamp(25px,4vw,42px);font-weight:800;letter-spacing:-.035em;text-shadow:0 4px 24px #00101f}}
      .intro-sub{{font-size:13px;color:#e0f2ff;letter-spacing:.04em}}
      .intro-mark{{width:66px;height:66px;border-radius:50%;border:1px solid #ffffff8c;display:grid;place-items:center;
        background:linear-gradient(145deg,#ffffff40,#ffffff0b);box-shadow:0 0 45px #63c9ff55,inset 0 1px #ffffffaa;
        animation:orbitPulse 2.2s ease-in-out infinite}}
      .intro-mark span{{width:27px;height:27px;border:3px solid #fff;border-right-color:#59d8ff;border-radius:50%;
        animation:spin 1.4s linear infinite}}
      .progress{{width:min(250px,62vw);height:3px;border-radius:9px;background:#ffffff45;overflow:hidden;margin-top:8px}}
      .progress i{{display:block;width:0;height:100%;background:#7de2ff;box-shadow:0 0 12px #7de2ff;transition:width .5s ease}}
      @keyframes spin{{to{{transform:rotate(360deg)}}}}
      @keyframes orbitPulse{{0%,100%{{transform:scale(.94);box-shadow:0 0 28px #63c9ff33}}50%{{transform:scale(1.06);box-shadow:0 0 58px #63c9ff88}}}}
      @media(max-width:600px){{.panel{{top:10px;left:10px}}.controls{{top:auto;bottom:58px;right:10px}}button{{padding:9px 11px}}
        .bottom{{bottom:10px}}.hint{{font-size:9px;padding:7px 9px}}}}
      @media(prefers-reduced-motion:reduce){{.intro-mark span{{animation:none}}.intro-mark{{animation:none}}.intro{{transition:none}}}}
    </style></head><body>
    <div id="map"></div>
    <div class="intro" id="intro">
      <div class="intro-mark"><span></span></div>
      <div class="intro-kicker">SIGMA · Geospatial intelligence</div>
      <div class="intro-title" id="introTitle">Menjelajahi Bumi</div>
      <div class="intro-sub" id="introSub">Dari perspektif global menuju Kota Malang</div>
      <div class="progress"><i id="progressBar"></i></div>
    </div>
    <div class="panel"><b>SIGMA · MODE 3D</b><small>Eksplorasi wilayah Kota Malang dengan citra satelit, batas administrasi, dan elevasi terrain. Putar peta dengan mouse atau layar sentuh.</small></div>
    <div class="controls">
      <button id="tilt">Sudut 3D</button>
      <button id="flat">Mode 2D</button>
      <button id="sat">Satelit</button>
      <button id="relief">Relief terrain</button>
      <button id="reset">Ulangi tur masuk</button>
    </div>
    <div class="bottom"><div class="hint">Batas administrasi · Data SIGMA Kota Malang</div><div class="hint">Citra © Esri · Elevasi © AWS Terrain Tiles</div></div>
    <script>
    const boundary={geojson_json};
    const cityBoundary={kota_json};
    const center={json.dumps(center)};
    const reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const map=new maplibregl.Map({{container:'map',center:center,zoom:1.15,pitch:0,bearing:0,
      maxPitch:80,projection:{{type:'globe'}},style:{{version:8,sources:{{
        satellite:{{type:'raster',tiles:['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}'],tileSize:256,
          attribution:'Tiles © Esri, Maxar, Earthstar Geographics'}},
        dem:{{type:'raster-dem',tiles:['https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{{z}}/{{x}}/{{y}}.png'],
          tileSize:256,encoding:'terrarium',maxzoom:15,attribution:'Elevation data © AWS Terrain Tiles'}}
      }},layers:[{{id:'satellite',type:'raster',source:'satellite'}}]}}}});
    map.addControl(new maplibregl.NavigationControl({{visualizePitch:true}}),'bottom-right');
    map.addControl(new maplibregl.ScaleControl({{maxWidth:110,unit:'metric'}}),'bottom-left');

    let introRunning=false;
    function setStage(title,sub,progress){{
      document.getElementById('introTitle').textContent=title;
      document.getElementById('introSub').textContent=sub;
      document.getElementById('progressBar').style.width=progress+'%';
    }}
    function revealBoundary(){{
      const duration=1500,start=performance.now();
      function frame(now){{
        const t=Math.min(1,(now-start)/duration),ease=1-Math.pow(1-t,3);
        map.setPaintProperty('kecamatan-fill','fill-opacity',.17*ease);
        map.setPaintProperty('kecamatan-glow','line-opacity',.48*ease);
        map.setPaintProperty('kecamatan-line','line-opacity',.78*ease);
        if(map.getLayer('batas-kota-glow')) map.setPaintProperty('batas-kota-glow','line-opacity',.95*ease);
        if(map.getLayer('batas-kota-line')) map.setPaintProperty('batas-kota-line','line-opacity',1*ease);
        if(t<1)requestAnimationFrame(frame);
        else{{
          setStage('Kota Malang','Lima kecamatan · Batas administrasi SIGMA',100);
          setTimeout(()=>document.getElementById('intro').classList.add('done'),700);
        }}
      }}
      requestAnimationFrame(frame);
    }}
    function cinematicEntry(){{
      if(introRunning)return;
      introRunning=true;
      let finished=false;
      const finishEntry=()=>{{
        if(finished)return;
        finished=true;
        setStage('Batas administrasi','Menampilkan batas kecamatan Kota Malang',92);
        revealBoundary();
        introRunning=false;
      }};
      document.getElementById('intro').classList.remove('done');
      setStage('Menjelajahi Bumi','Memulai perjalanan dari tampilan global',8);
      map.stop();
      // Globe sudah menjadi proyeksi awal. Hindari mengganti proyeksi saat animasi berjalan.
      map.jumpTo({{center:[center[0]+0.0001,center[1]],zoom:1.15,pitch:0,bearing:0}});
      map.setPaintProperty('kecamatan-fill','fill-opacity',0);
      map.setPaintProperty('kecamatan-glow','line-opacity',0);
      map.setPaintProperty('kecamatan-line','line-opacity',0);
      if(map.getLayer('batas-kota-glow')) map.setPaintProperty('batas-kota-glow','line-opacity',0);
      if(map.getLayer('batas-kota-line')) map.setPaintProperty('batas-kota-line','line-opacity',0);
      setTimeout(()=>{{if(!finished)setStage('Menuju Indonesia','Memperbesar kawasan Asia Tenggara',28);}},900);
      setTimeout(()=>{{if(!finished)setStage('Mendekati Jawa Timur','Mengunci posisi geografis Kota Malang',58);}},2800);
      setTimeout(()=>{{if(!finished)setStage('Memasuki Kota Malang','Menampilkan batas administrasi wilayah',82);}},4900);
      // Pasang listener SEBELUM flyTo agar event moveend tidak terlewat.
      map.once('moveend',finishEntry);
      map.flyTo({{center:center,zoom:11.35,pitch:58,bearing:-18,duration:reduced?50:7600,
        curve:1.48,speed:.72,essential:true}});
      // Fallback jika browser/iframe tidak mengirim event moveend.
      setTimeout(()=>{{
        if(!finished){{
          map.stop();
          map.easeTo({{center:center,zoom:11.35,pitch:58,bearing:-18,duration:900}});
          map.once('moveend',finishEntry);
          setTimeout(finishEntry,1400);
        }}
      }},9000);
    }}

    map.on('load',()=>{{
      map.setTerrain({{source:'dem',exaggeration:1.35}});
      map.addSource('kecamatan',{{type:'geojson',data:boundary}});
      map.addSource('batas-kota',{{type:'geojson',data:cityBoundary}});
      map.addLayer({{id:'kecamatan-fill',type:'fill',source:'kecamatan',
        paint:{{'fill-color':'#21b9ee','fill-opacity':0,'fill-outline-color':'#ffffff'}}}});
      map.addLayer({{id:'kecamatan-glow',type:'line',source:'kecamatan',
        paint:{{'line-color':'#20cfff','line-width':8,'line-opacity':0,'line-blur':3}}}});
      map.addLayer({{id:'kecamatan-line',type:'line',source:'kecamatan',
        paint:{{'line-color':'#ffffff','line-width':2.8,'line-opacity':0,
          'line-gap-width':0}}}});
      // Garis terluar hasil dissolve lima kecamatan: batas resmi wilayah Kota Malang.
      map.addLayer({{id:'batas-kota-glow',type:'line',source:'batas-kota',
        paint:{{'line-color':'#ffbf24','line-width':12,'line-opacity':0,'line-blur':5}}}});
      map.addLayer({{id:'batas-kota-line',type:'line',source:'batas-kota',
        paint:{{'line-color':'#fff7cf','line-width':5.5,'line-opacity':0,
          'line-dasharray':[1.2,0.25]}}}});
      map.addLayer({{id:'kecamatan-label',type:'symbol',source:'kecamatan',
        layout:{{'text-field':['coalesce',['get','nama_kec'],'Kecamatan'],
          'text-font':['Open Sans Bold','Arial Unicode MS Bold'],'text-size':13,
          'text-allow-overlap':false,'text-anchor':'center'}},
        paint:{{'text-color':'#123b5a','text-halo-color':'#ffffff','text-halo-width':2.2,
          'text-opacity':0}}}});
      map.setPaintProperty('kecamatan-label','text-opacity',.95);
      map.on('click','kecamatan-fill',e=>{{
        const p=e.features[0].properties||{{}};
        const title=String(p.nama_kec||'Kecamatan').replace(/[<>&"']/g,'');
        new maplibregl.Popup({{closeButton:true,offset:12}})
          .setLngLat(e.lngLat).setHTML('<b>'+title+'</b>').addTo(map);
      }});
      map.on('mouseenter','kecamatan-fill',()=>map.getCanvas().style.cursor='pointer');
      map.on('mouseleave','kecamatan-fill',()=>map.getCanvas().style.cursor='');
      if(reduced){{
        map.jumpTo({{center:center,zoom:11.35,pitch:58,bearing:-18}});
        revealBoundary();
        document.getElementById('intro').classList.add('done');
      }}else{{
        setTimeout(cinematicEntry,450);
      }}
    }});
    document.getElementById('tilt').onclick=()=>map.easeTo({{pitch:68,bearing:-25,duration:1000}});
    document.getElementById('flat').onclick=()=>map.easeTo({{pitch:0,bearing:0,duration:900}});
    document.getElementById('sat').onclick=()=>map.setPaintProperty('satellite','raster-opacity',1);
    document.getElementById('relief').onclick=()=>map.setTerrain({{source:'dem',exaggeration:2.1}});
    document.getElementById('reset').onclick=cinematicEntry;
    </script></body></html>
    """
    st.html("""
    <style>
    .sg-3d-head{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;
      padding:14px 0 18px;border-bottom:1px solid #87969a55;margin-bottom:14px}
    .sg-3d-head h2{margin:0;font-size:1.55rem}.sg-3d-head p{margin:4px 0 0;opacity:.72;font-size:.9rem}
    </style>
    <div class="sg-3d-head"><div><h2>Eksplorasi Spasial 3D</h2><p>Perjalanan visual dari globe bumi menuju batas administrasi Kota Malang.</p></div></div>
    """)
    components.html(page,height=690,scrolling=False)

def main():
    # Gaya loading bermerek SIGMA untuk proses pengambilan data.
    st.html("""
    <style>
      [data-testid="stSpinner"]{padding:18px 22px!important;margin:12px 0!important;
        border:1px solid #dce8f2!important;border-radius:16px!important;
        background:linear-gradient(120deg,#ffffff,#f0f7ff,#fff9e8)!important;
        box-shadow:0 10px 28px rgba(31,74,112,.10)!important}
      [data-testid="stSpinner"] > div{gap:13px!important;align-items:center!important}
      [data-testid="stSpinner"] svg{width:27px!important;height:27px!important;
        color:#e7ad19!important;stroke:#e7ad19!important;stroke-width:3!important}
      [data-testid="stSpinner"] p{color:#234766!important;font-weight:700!important;
        letter-spacing:.2px!important;font-size:14px!important}
      [data-testid="stSpinner"] p:after{content:"  SIGMA Geoportal Kota Malang";
        display:block;font-size:10px;font-weight:600;letter-spacing:1.2px;
        color:#7b91a5;margin-top:4px;text-transform:uppercase}
      @media(prefers-reduced-motion:reduce){[data-testid="stSpinner"] *{animation-duration:.01ms!important}}
    </style>
    """)
    try:
        with st.spinner("Sedang menyiapkan data spasial..."):
            try:
                total=df(SQL_TOTAL).iloc[0]
            except ProgrammingError:
                # Beberapa versi skema praktikum memakai nama tabel faskes berbeda.
                total=df(SQL_TOTAL.replace("count(*) FROM fasilitas_kesehatan",
                                           "sum(jumlah_faskes) FROM v_ringkasan_kecamatan")).iloc[0]
        view=st.query_params.get("view","beranda")
        if view == "3d":
            kec=gdf(SQL_KEC)
            judul(total)
            render_3d(kec)
            st.html('<div class="sg-foot">SIGMA Geoportal Kota Malang · Mode eksplorasi 3D</div>')
            return
        if view != "peta":
            beranda(total)
            return
        judul(total)
        halaman=[sekolah,radius_layanan,bahaya,lahan,ringkasan,katalog,universitas]
        # Menu aktif saja yang memanggil PostGIS. Pertahankan filter antarhalaman.
        for key in ("wilayah","jenjang","cari","radius","masalah","tutupan","jarak","indikator","dataset"):
            if key in st.session_state:
                st.session_state[key]=st.session_state[key]
        if "on_change" in inspect.signature(st.tabs).parameters:
            tabs=st.tabs(NAV,key="navigasi",on_change="rerun")
            idx=next((i for i,t in enumerate(tabs) if t.open),0)
            tempat=tabs[idx]
        else:
            pilih=st.radio("Menu",NAV,horizontal=True,label_visibility="collapsed")
            idx=NAV.index(pilih)
            tempat=st.container()
        with tempat:
            kec=gdf(SQL_KEC) if idx in (0,1,2,6) else None
            halaman[idx](kec)
        st.html('<div class="sg-foot">Geoportal Kota Malang &nbsp; / &nbsp; Infrastruktur Informasi Geospasial · Teknik Geomatika ITS</div>')
    except Exception:
        error_id = uuid.uuid4().hex[:8].upper()
        logging.exception("SIGMA application error [%s]", error_id)
        st.error("SIGMA belum dapat memuat halaman. Silakan coba lagi beberapa saat.")
        st.caption(f"Kode diagnostik: {error_id}. Tim pengelola dapat mencocokkannya dengan log aplikasi Streamlit.")
        if st.button("Muat ulang halaman", type="primary"):
            st.rerun()

if __name__=="__main__":
    main()
