// ===== ARA KONTROL VERİSİ — her yeni raporda yalnızca burası güncellenir =====
// SAAT_NOKTASI: kontrol saati (13 = 13:00, 15.5 = 15:30). Mesai BAS–BIT.
const SAAT_NOKTASI = 19, BAS = 10, BIT = 20;
const D = [ // şube, segment, personel, Cumartesi hedefi (Mn TL), gerçekleşen ciro (Mn TL) — 19:00 raporu
  ['Nalçacı','A+',17,60.3,46.35],['Çallı','C',7,19.6,12.5],['Karaman','C',6,21.1,16.5],['Denizli','A+',16,60.3,27.366],
  ['Kepez','A+',14,59.6,29.794],['Antalya','A',10,37.7,26.7],['Buca','B+',7,21.1,8.85],['Manavgat','A',8,31.7,15.2],
  ['Mevlana','B+',11,40.0,18.25],['Isparta','B+',7,25.6,4.999994],['Alanya','C',9,23.4,7.65],['Ereğli','C',8,19.6,12.8]];
