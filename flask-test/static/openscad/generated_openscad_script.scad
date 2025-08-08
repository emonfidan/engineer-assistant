// Parametreler
silindir_yaricap = 5; // Silindirin taban yarıçapı (mm)
silindir_yukseklik = 10; // Silindirin yüksekliği (mm)
kulak_yukseklik = 15; // Tavşan kulaklarının yüksekliği (mm)
kulak_genislik = 3; // Tavşan kulaklarının genişliği (mm)
kulak_yaricap = 1.5; // Tavşan kulaklarının oval kısmının yarıçapı (mm)
kulak_araligi = 6; // İki kulak arasındaki mesafe (mm)
govde_yaricap = 12; // Tavşanın gövdesinin yarıçapı (mm)
govde_yukseklik = 20; // Tavşanın gövdesinin yüksekliği (mm)
goz_yaricap = 1; // Tavşanın göz yarıçapı (mm)
goz_araligi = 4; // İki göz arasındaki mesafe (mm)
burun_yukseklik = 2; // Tavşanın burun yüksekliği (mm)
burun_genislik = 2; // Tavşanın burun genişliği (mm)
burun_derinlik = 2; // Tavşanın burun derinliği (mm)
kol_yukseklik = 16; // Tavşanın kol uzunluğu (mm)
kol_yaricap = 3; // Tavşanın kol kalınlığı (mm)
kol_mesafesi = 10; // Kolun gövdeden uzaklığı (mm)
$fn = 100; // Çember ve oval şekil kalitesi

// Tavşan kulağı modülü
module tavsan_kulagi() {
    union() {
        // Kulak gövdesi (dikdörtgen)
        translate([-kulak_genislik/2, 0, 0])
            cube([kulak_genislik, kulak_yaricap*2, kulak_yukseklik]);
        
        // Oval üst kısmı
        translate([0, kulak_yaricap, kulak_yukseklik])
            sphere(r = kulak_yaricap);
    }
}

// Tavşanın kafa modülü
module tavsan_kafasi() {
    union() {
        // Kafa (silindir)
        cylinder(h = silindir_yukseklik, r = silindir_yaricap);

        // Sol kulak
        translate([-kulak_araligi/2, 0, silindir_yukseklik])
            tavsan_kulagi();

        // Sağ kulak
        translate([kulak_araligi/2, 0, silindir_yukseklik])
            tavsan_kulagi();

        // Gözler
        translate([-goz_araligi/2, silindir_yaricap - 1, silindir_yukseklik / 2])
            sphere(r = goz_yaricap);
        translate([goz_araligi/2, silindir_yaricap - 1, silindir_yukseklik / 2])
            sphere(r = goz_yaricap);

        // Burun
        translate([0, silindir_yaricap, silindir_yukseklik / 2 - 1])
            cube([burun_genislik, burun_derinlik, burun_yukseklik], center = true);
    }
}

// Tavşanın gövde modülü
module tavsan_govdesi() {
    cylinder(h = govde_yukseklik, r = govde_yaricap);
}

// Tavşanın kol modülü
module tavsan_kolu() {
    rotate([90, 0, 0])
        cylinder(h = kol_yukseklik, r = kol_yaricap);
}

// Ana modül
module tavsan() {
    union() {
        // Gövde
        tavsan_govdesi();

        // Kafa
        translate([0, 0, govde_yukseklik])
            tavsan_kafasi();

        // Sol kol
        translate([-govde_yaricap - kol_mesafesi, 0, govde_yukseklik / 2])
            tavsan_kolu();

        // Sağ kol
        translate([govde_yaricap + kol_mesafesi, 0, govde_yukseklik / 2])
            tavsan_kolu();
    }
}

// Çalıştır
tavsan();