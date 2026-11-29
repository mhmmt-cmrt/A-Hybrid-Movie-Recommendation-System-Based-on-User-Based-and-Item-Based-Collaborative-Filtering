
#*********************************************************
#Verinin düzenlenmesi ve model için hazırlanması
#*********************************************************

import pandas as pd
import numpy as np

pd.pandas.set_option('display.max_columns', None)
pd.pandas.set_option('display.width', 500)

filmler = pd.read_csv("datasetSmall/movies.csv")
filmler.head()
filmler.shape
print(filmler.shape)

puanlar = pd.read_csv("datasetSmall/ratings.csv")
puanlar.head()
puanlar.shape
puanlar["userId"].nunique()


######################################
#veri seti bilgilerini yazar
######################################
egitim = puanlar[['userId', 'movieId', 'rating']]
print('>> {} tane kullanicidan {} satir verisi vardir'.format(len(egitim.userId.unique()),len(puanlar)))
print('>> toplam yapilan puanlama sayisi: ',egitim.shape[0],' dir')
print('>> sahip oldugumuz benzersiz kullanici sayisi:', len(egitim.userId.unique()))
print('>> sahip oldugumuz benzersiz film sayisi:', len(egitim.movieId.unique()))
print('>> maksimum oy degeri: %d'%egitim.rating.max())
print('>> minumum oy degeri: %d' %egitim.rating.min())


birlesik_tablo = filmler.merge(puanlar, how="left", on="movieId")
birlesik_tablo.info()

#############################################################################
# Herbir film için toplam kaç kişinin oy kullanıldığını hesaplıyoruz.
# kalabalığın bilgeliği kavramı üzerine en çok değerlenen filmleri alırız.
# çünkü ne kadar çok yorum varsa değer o kadar genelleştirilebilir.
#############################################################################

print(birlesik_tablo.columns)
degerlendirme_sayisi = pd.DataFrame(birlesik_tablo["title"].value_counts())
print(degerlendirme_sayisi.columns)

yetersiz_degerlenmis = degerlendirme_sayisi[degerlendirme_sayisi.iloc[:, 0] < 100].index
yetersiz_degerlenmis.shape
yeterli_degerlenmis = birlesik_tablo[~birlesik_tablo["title"].isin(yetersiz_degerlenmis)]
yeterli_degerlenmis.shape

kullaniciFilmDf = yeterli_degerlenmis.pivot_table(index=["userId"], columns=["title"], values="rating")
kullaniciFilmDf.head(10)


#############################################################################
#bias-1 için az popüler olanların incelemesi
#############################################################################

# Yetersiz değerlendirilen filmleri bulma (100 veya daha az değerlendirme)v
yetersiz_degerlenen_film_isimleri = degerlendirme_sayisi[degerlendirme_sayisi.iloc[:, 0] < 100].index

print("yetersiz degerlenen film sayisi: ", len(yetersiz_degerlenen_film_isimleri))

# Yetersiz değerlendirilen filmlerin tüm kayıtlarını alma
yetersiz_filmler = birlesik_tablo[birlesik_tablo["title"].isin(yetersiz_degerlenen_film_isimleri)]
print(len(yetersiz_filmler))

# Bu filmler arasından 5 puan alan değerlendirmeleri bulma
bes_puan_alan_filmler = yetersiz_filmler[yetersiz_filmler["rating"] == 5]

print("5 puan alan yetersiz değerlendirilen film sayısı: ", len(bes_puan_alan_filmler))

# Film isimlerine göre 5 puan sayısını hesaplama
bes_puan_sayilari = bes_puan_alan_filmler.groupby("title").size().sort_values(ascending=False)

# Sonuçları gösterme
print("yetersiz değerlendirilmiş filmler arasindan 5 puan alma sayilari :")
print(bes_puan_sayilari)

kullanici_film_df_yetersiz = yetersiz_filmler.pivot_table(index=["userId"], columns=["title"], values="rating")

#####################################################################################
#bias-2 için popülerite katsayılarının hesaplanması ve normalizasyon yapilmasi
#####################################################################################
popularite_tablosu = pd.DataFrame(birlesik_tablo["title"].value_counts())
popularite_tablosu["popularite"] = pd.DataFrame(birlesik_tablo["title"].value_counts())
popularite_tablosu = popularite_tablosu.drop(columns='count')

print(popularite_tablosu.head(10))

def normalize_populerlik(popularite_tablosu):
    min_deger = popularite_tablosu["popularite"].min()
    max_deger = popularite_tablosu["popularite"].max()
    for i in popularite_tablosu["popularite"]:
        popularite_tablosu["normalized_pop"] = ((popularite_tablosu["popularite"] - min_deger) / (max_deger - min_deger))

    return popularite_tablosu

normalized_popularite_tablosu = normalize_populerlik(popularite_tablosu)
normalized_popularite_tablosu.reset_index()
normalized_popularite_tablosu.rename(columns={'index': 'title'})
normalized_popularite_tablosu = normalized_popularite_tablosu.merge(filmler, how="left", on="title")
normalized_popularite_tablosu = pd.DataFrame(normalized_popularite_tablosu)

#########################################################################################

# buraya kadarki tüm işlemleri fonksiyonlaştırması
"""
def kullanici_film_df_olustur():
    import pandas as pd
    filmler = pd.read_csv("datasetSmall/movies.csv")
    puanlar = pd.read_csv("datasetSmall/ratings.csv")

    birlesik_tablo = filmler.merge(puanlar, how="left", on="movieId")

    degerlendirme_sayisi = pd.DataFrame(birlesik_tablo["title"].value_counts())
    yetersiz_degerlenmis = degerlendirme_sayisi[degerlendirme_sayisi.iloc[:, 0] < 100].index
    yeterli_degerlenmis = birlesik_tablo[~birlesik_tablo["title"].isin(yetersiz_degerlenmis)]

    popularite_tablosu = pd.DataFrame(birlesik_tablo["title"].value_counts())
    popularite_tablosu["popularite"] = pd.DataFrame(birlesik_tablo["title"].value_counts())
    popularite_tablosu = popularite_tablosu.drop(columns='count')

    normalized_popularite_tablosu = normalize_populerlik(popularite_tablosu)
    normalized_popularite_tablosu = normalized_popularite_tablosu.reset_index()
    normalized_popularite_tablosu = normalized_popularite_tablosu.rename(columns={'index': 'title'})
    normalized_popularite_tablosu = normalized_popularite_tablosu.merge(filmler, how="left", on="title")
    normalized_popularite_tablosu = pd.DataFrame(normalized_popularite_tablosu)
  
    kullaniciFilmDf = yeterli_degerlenmis.pivot_table(index=["userId"], columns=["title"], values="rating")
    return kullaniciFilmDf

kullaniciFilmDf = kullanici_film_df_olustur()
"""
#************************************************************************
#tavsiye Yapılacak Kullanıcının İzlediği Filmlerin Belirlenmesi
#************************************************************************
rasgele_kullanici = 25

rasgele_kullanici_df = kullaniciFilmDf[kullaniciFilmDf.index == rasgele_kullanici]
rasgele_kullanici_df.shape

izlenen_filmler = rasgele_kullanici_df.columns[rasgele_kullanici_df.notna().any()].to_list()

print(f"rasgele_kullanicinin({rasgele_kullanici}) izledigi film sayisi: ", len(izlenen_filmler))

#**********************************************************************************************
#Aynı Filmleri İzleyen Diğer Kullanıcıların Verisine ve Id'lerinin bulunması 
#************************************************************************************************

izlenen_filmler_df = kullaniciFilmDf[izlenen_filmler]
print(izlenen_filmler_df.head(10))
izlenen_filmler_df.shape

#sutunlarda ki benzersiz film sayisi = rasgele kullanıcının izlediği film sayisi

kullanici_film_sayisi = izlenen_filmler_df.T.notnull().sum()
kullanici_film_sayisi = kullanici_film_sayisi.reset_index()

#film_sayisi: Hedef kullanıcıyla ortak değerlendirdiği film sayısı.
kullanici_film_sayisi.columns = ["userId", "film_sayisi"]
print(kullanici_film_sayisi.head(10))
kullanici_film_sayisi.shape

#herhangi bir kullanıcının hedef kullanıcıyla değerlendirdiği maksimum ortak film sayısı
max(kullanici_film_sayisi["film_sayisi"])

################################################################################################
#Seçilen kullanıcının izlediği filmlerin en az %80'ini izleyen diğer kullanıcılarının bulunması
################################################################################################

yuzde = len(izlenen_filmler) * 80 / 100

ortak_film_izleyenler = kullanici_film_sayisi[kullanici_film_sayisi["film_sayisi"] > yuzde]["userId"]
print("ortak film izleyen kullanicilar: ", ortak_film_izleyenler.tolist())

#*******************************************************************************
# Öneri Yapılacak Kullanıcı ile En Benzer Kullanıcıların Belirlenmesi
#*******************************************************************************

guncelVeri = izlenen_filmler_df[izlenen_filmler_df.index.isin(ortak_film_izleyenler)]
print(guncelVeri.head(10))

# Kullanıcıların birbirleri ile olan korelasyonlarının bulunacağı yeni bir korelasyonVerisi oluşturma
korelasyon_verisi = guncelVeri.T.corr().unstack().sort_values()
korelasyon_verisi = pd.DataFrame(korelasyon_verisi, columns=["korelasyon"])
korelasyon_verisi.index.names = ['Kullanici_id_1', 'Kullanici_id_2']
korelasyon_verisi = korelasyon_verisi.reset_index()


en_iyi_kullanicilar = korelasyon_verisi[(korelasyon_verisi["Kullanici_id_1"] == rasgele_kullanici) & (korelasyon_verisi["korelasyon"] >= 0.60)][["Kullanici_id_2", "korelasyon"]].reset_index(drop=True)

en_iyi_kullanicilar = en_iyi_kullanicilar.sort_values(by='korelasyon', ascending=False)
en_iyi_kullanicilar = en_iyi_kullanicilar.rename(columns={"Kullanici_id_2": "userId"})

en_iyi_kullanicilar.head()

puanlar = pd.read_csv("datasetSmall/ratings.csv")
topn_kullanici_puan = en_iyi_kullanicilar.merge(puanlar[["userId", "movieId", "rating"]], how='inner')

topn_kullanici_puan = normalized_popularite_tablosu.merge(topn_kullanici_puan[["userId", "movieId", "korelasyon", "rating"]], how='inner')
########################################################################################3333

# hedef kullanıcıyı kendi komşu kullanıcı listesinden çıkarma
topn_kullanici_puan = topn_kullanici_puan[topn_kullanici_puan["userId"] != rasgele_kullanici]
topn_kullanici_puan["userId"].unique()
topn_kullanici_puan.head()

#############################################
# Ağırlıklı ortalama Score'un Hesabı
#############################################

topn_kullanici_puan['weighted_rating'] = topn_kullanici_puan['korelasyon'] * topn_kullanici_puan['rating']

bias = 0.5

topn_kullanici_puan['normalized_weighted_rating'] = ((topn_kullanici_puan['weighted_rating']) - ((topn_kullanici_puan['normalized_pop']) * bias))

topn_kullanici_puan.head()

#########################################################################################################################333
tavsiyeEt = topn_kullanici_puan[topn_kullanici_puan["normalized_weighted_rating"] > 3].sort_values("korelasyon", ascending=False)
#type(tavsiyeEt)

def hata_k_o_k(tahminler):
    h_k_Ort = np.mean(
        [float((x - y) ** 2) for x, y in zip(tahminler['rating'], tahminler['weighted_rating'])]
    )
    h_k_o_Karekok = np.sqrt(h_k_Ort)

    return h_k_o_Karekok

a = hata_k_o_k(tavsiyeEt)
print("hata oranı : ", a)
############################################################################################################################

tavsiyeler = topn_kullanici_puan.groupby('movieId').agg({"normalized_weighted_rating": "mean"})
tavsiyeler = tavsiyeler.reset_index()
tavsiyeler.head()

tavsiyeler[tavsiyeler["normalized_weighted_rating"] > 3]
tavsiyeEdilecekler = tavsiyeler[tavsiyeler["normalized_weighted_rating"] > 3].sort_values("normalized_weighted_rating", ascending=False)

filmler = pd.read_csv("datasetSmall/movies.csv")
tavsiyeEdilecekler.merge(filmler[["movieId", "title"]])["title"][:5]

print("tavsiye edilen filmler: ", tavsiyeEdilecekler.merge(filmler[["movieId", "title"]])["title"][:5])

#############################################
#Item-Based Recommendation
#############################################
kullanici = 25

filmler = pd.read_csv("datasetSmall/movies.csv")
puanlar = pd.read_csv("datasetSmall/ratings.csv")

# Kullanıcının 5 puan verdiği filmleri en güncelden eskiye sırala
bes_puanli_filmler = puanlar[
    (puanlar["userId"] == kullanici) &
    (puanlar["rating"] == 5.0)
].sort_values(by="timestamp", ascending=False)

uygun_filmler = bes_puanli_filmler.merge(
    filmler[["movieId", "title"]],
    on="movieId",
    how="inner"
)

uygun_filmler = uygun_filmler[
    uygun_filmler["title"].isin(kullaniciFilmDf.columns)
]

if not uygun_filmler.empty:
    film_id = uygun_filmler.iloc[0]["movieId"]
    film_adi = uygun_filmler.iloc[0]["title"]

else:
    # 5 puanlı film bulunamazsa puanları yüksekten düşüğe kontrol et
    for puan in sorted(puanlar["rating"].unique(), reverse=True):

        aday_filmler = puanlar[
            (puanlar["userId"] == kullanici) &
            (puanlar["rating"] == puan)
        ].sort_values(by="timestamp", ascending=False)

        aday_filmler = aday_filmler.merge(
            filmler[["movieId", "title"]],
            on="movieId",
            how="inner"
        )

        aday_filmler = aday_filmler[
            aday_filmler["title"].isin(kullaniciFilmDf.columns)
        ]

        if not aday_filmler.empty:
            film_id = aday_filmler.iloc[0]["movieId"]
            film_adi = aday_filmler.iloc[0]["title"]
            break

# Film bulunduysa Item-Based önerilerini hesapla
if "film_adi" in locals():
    print("Seçilen film:", film_adi)

    film_df = kullaniciFilmDf[film_adi]

    item_based_öneriler = kullaniciFilmDf.apply(
        lambda x: x.corr(film_df)
    ).dropna().sort_values(ascending=False)

    print(
        item_based_öneriler
        .drop(index=film_adi, errors="ignore")
        .head(5)
    )
else:
    print("Matriste kullanıcının puanladığı uygun film bulunamadı.")



print("Modelin tavsiye ettiği filmler:")

# User-Based önerileri
user_based_liste = tavsiyeEdilecekler.merge(
    filmler[["movieId", "title"]],
    on="movieId",
    how="left"
)[["title"]].head(5)

user_based_liste["Model"] = "User-Based"


# Item-Based önerileri
item_based_liste = (
    item_based_öneriler
    .dropna()
    .drop(index=film_adi, errors="ignore")
    .head(5)
    .reset_index()
)

item_based_liste.columns = ["title", "Korelasyon"]
item_based_liste.drop(columns="Korelasyon", inplace=True)
item_based_liste["Model"] = "Item-Based"


# İki listeyi birleştir
sonuc = pd.concat(
    [user_based_liste, item_based_liste],
    ignore_index=True
)

sonuc.index = range(1, len(sonuc) + 1)

print(sonuc[["title", "Model"]])



