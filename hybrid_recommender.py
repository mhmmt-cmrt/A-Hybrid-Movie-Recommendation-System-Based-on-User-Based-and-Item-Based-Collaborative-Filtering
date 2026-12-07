from item_based_model import item_based_modelini_calistir
from user_based_model import user_based_modelini_calistir

item_based_liste, item_based_rmse = item_based_modelini_calistir(hedef_kullanici=25)
user_based_liste, kullanici_rmse = user_based_modelini_calistir(rasgele_kullanici=25)

print(item_based_liste)
print(item_based_rmse)

print(user_based_liste)
print(kullanici_rmse)
