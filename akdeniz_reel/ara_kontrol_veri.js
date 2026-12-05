// ===== ARA KONTROL VERİSİ — her yeni raporda yalnızca burası güncellenir =====
// SAAT_NOKTASI: kontrol saati (13 = 13:00, 15.5 = 15:30). Mesai BAS–BIT.
const SAAT_NOKTASI = 16, BAS = 10, BIT = 20;
const D = [ // şube, segment, personel, Cumartesi hedefi (Mn TL), gerçekleşen ciro (Mn TL) — 16:00 raporu
  ['Nalçacı','A+',17,60.3,35.65],['Çallı','C',7,19.6,12.0],['Karaman','C',6,21.1,14.0],['Denizli','A+',16,60.3,17.05],
  ['Kepez','A+',14,59.6,22.594],['Antalya','A',10,37.7,17.4],['Buca','B+',7,21.1,6.65],['Manavgat','A',8,31.7,8.2],
  ['Mevlana','B+',11,40.0,9.8],['Isparta','B+',7,25.6,1.499991],['Alanya','C',9,23.4,6.95],['Ereğli','C',8,19.6,9.8]];
