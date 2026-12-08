
import pandas as pd
import matplotlib.pyplot as plt

pd.set_option('display.max_columns', None)
pd.set_option('display.width', 500)

from collections               import defaultdict
from item_based_recommender_v2 import item_based_modelini_calistir_v2
from item_based_recommender    import item_based_modelini_calistir
from user_based_recommender    import user_based_modelini_calistir, veriyi_oku

film_yolu="dataset1m/movies.dat"
puan_yolu="dataset1m/ratings.dat"

filmler, puanlar = veriyi_oku(film_yolu, puan_yolu)

# korelasyona göre liste gelir
# item_based_liste, item_based_rmse = item_based_modelini_calistir(hedef_kullanici=25)

# final scoruna göre liste gelir
item_based_liste, item_based_rmse = item_based_modelini_calistir_v2(hedef_kullanici=25)

user_based_liste, user_based_rmse = user_based_modelini_calistir(rasgele_kullanici=25)


print("===================================")
print(" ITEM-BASED ÖNERİLER ")
print("===================================")
print(item_based_liste)
print("\n-----------------------------------")
print("ITEM-BASED RMSE: ",item_based_rmse.round(4))
print("-----------------------------------")


print("===================================")
print(" USER-BASED ÖNERİLER ")
print("===================================")
print(user_based_liste)
print("\n-----------------------------------")
print("USER-BASED RMSE: ",user_based_rmse.round(4))
print("-----------------------------------")



import pandas as pd
from collections import defaultdict
from sklearn.preprocessing import MinMaxScaler

def hybrid_recommend(user_df, item_df, 
                     rmse_user, rmse_item,
                     user_id_col='movieId',
                     user_score_col='normalized_weighted_rating',
                     item_id_col='movieId',
                     item_score_col='ortalama_korelasyon',
                     top_n=10):
    
    # 1. Ağırlıkları hesapla
    w_u = 1 / rmse_user
    w_i = 1 / rmse_item
    total = w_u + w_i
    w_u /= total
    w_i /= total
    
    scores = defaultdict(float)
    
    # 2. User-based skorları(ağırlıklı ortalama) normalize et (0-1 arası)
    user_scores = user_df[[user_id_col, user_score_col]].copy()
    user_scores[user_score_col] = MinMaxScaler().fit_transform(
        user_scores[[user_score_col]]
    )
    
    for _, row in user_scores.iterrows():
        movie = row[user_id_col]
        score = row[user_score_col]
        scores[movie] += w_u * score
    
    # 3. Item-based skorları(korelasyon) normalize et (0-1 arası)
    item_scores = item_df[[item_id_col, item_score_col]].copy()
    item_scores[item_score_col] = MinMaxScaler().fit_transform(
        item_scores[[item_score_col]]
    )
    
    for _, row in item_scores.iterrows():
        movie = row[item_id_col]
        score = row[item_score_col]
        scores[movie] += w_i * score
    
    # 4. En iyi top_n film
    sorted_movies = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    hybrid_df = pd.DataFrame(
        sorted_movies,
        columns=["movieId", "hybrid_score"]
    )

    # Film bilgilerini ekle
    hybrid_df = hybrid_df.merge(filmler, on="movieId", how="left")

    # item based versiyonuna göre kolonları kontrol ediyoruz
    # çünkü versiyon 2 de predicted_rating, final_score sutunlarıda mevcut

    item_sutunlari = ["movieId","ortalama_korelasyon", "benzedigi_film_sayisi"]

    if "predicted_rating" in item_based_liste.columns:
        item_sutunlari.append("predicted_rating")

    if "final_score" in item_based_liste.columns:
        item_sutunlari.append("final_score")

    hybrid_df = hybrid_df.merge(
    user_based_liste[["movieId", "normalized_weighted_rating"]],
    on="movieId",how="outer"
    ).merge(
    item_based_liste[item_sutunlari],on="movieId",how="outer")

    # Hybrid score'a göre büyükten küçüğe sırala
    hybrid_df.sort_values(
        by="hybrid_score",
        ascending=False,
        inplace=True
    )

    hybrid_df = hybrid_df.fillna("-")
    hybrid_df.reset_index(drop=True, inplace=True)

    return hybrid_df.head(top_n)


# ========================================
hybrid_list = hybrid_recommend(
    user_df=user_based_liste,
    item_df=item_based_liste,
    rmse_user=user_based_rmse,
    rmse_item=item_based_rmse,
    top_n=10
)

print("\n===================================")
print(" HİBRİT MODELİN ÖNERİLERİ ")
print("===================================\n")
print(hybrid_list)

