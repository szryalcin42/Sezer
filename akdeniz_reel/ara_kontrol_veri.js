// ===== ARA KONTROL VERİSİ — her yeni raporda yalnızca burası güncellenir =====
// SAAT_NOKTASI: kontrol saati (13 = 13:00, 15.5 = 15:30). Mesai BAS–BIT.
const SAAT_NOKTASI = 14, BAS = 10, BIT = 20;
const D = [ // şube, segment, personel, Cumartesi hedefi (Mn TL), gerçekleşen ciro (Mn TL) — 14:00 raporu
  ['Nalçacı','A+',17,60.3,30.9],['Çallı','C',7,19.6,8.0],['Karaman','C',6,21.1,7.0],['Denizli','A+',16,60.3,13.3],
  ['Kepez','A+',14,59.6,11.594],['Antalya','A',10,37.7,6.0],['Buca','B+',7,21.1,2.2],['Manavgat','A',8,31.7,3.2],
  ['Mevlana','B+',11,40.0,2.4],['Isparta','B+',7,25.6,0.5],['Alanya','C',9,23.4,0.4],['Ereğli','C',8,19.6,0]];
