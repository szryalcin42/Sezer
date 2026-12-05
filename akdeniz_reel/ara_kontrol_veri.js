// ===== ARA KONTROL VERİSİ — her yeni raporda yalnızca burası güncellenir =====
// SAAT_NOKTASI: kontrol saati (13 = 13:00, 15.5 = 15:30). Mesai BAS–BIT.
const SAAT_NOKTASI = 13, BAS = 10, BIT = 20;
const D = [ // şube, segment, personel, Cumartesi hedefi (Mn TL), gerçekleşen ciro (Mn TL)
  ['Çallı','C',7,19.6,8.0],['Nalçacı','A+',17,60.3,19.5],['Denizli','A+',16,60.3,11.5],['Karaman','C',6,21.1,4.0],
  ['Kepez','A+',14,59.6,9.6],['Antalya','A',10,37.7,5.0],['Buca','B+',7,21.1,1.5],['Mevlana','B+',11,40.0,1.8],
  ['Manavgat','A',8,31.7,1.2],['Alanya','C',9,23.4,0.4],['Isparta','B+',7,25.6,0],['Ereğli','C',8,19.6,0]];
