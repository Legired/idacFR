import unicodedata
NOMS = {'アルテッツァ':'Altezza','エボⅢ':'Evo III','エボⅣ':'Evo IV','エボⅤ':'Evo V','エボⅥ':'Evo VI','エボⅦ':'Evo VII','カプチーノ':'Cappuccino','ケイマン':'Cayman',
'シルエイティ':'Sileighty','スイフトスポーツ':'Swift Sport','スマイリー酒井':'Smiley Sakai','ニセプロジェクトＤ':'Faux Project D','ランエボVIの男':"L'homme à la Lancer Evo VI",
'ランエボVの男':"L'homme à la Lancer Evo V",'中村健太':'Kenta Nakamura','中里毅':'Takeshi Nakazato','久保英次':'Eiji Kubo','乾信司':'Shinji Inui','二宮大輝':'Daiki Ninomiya',
'佐藤真子':'Mako Sato','健二':'Kenji','北条凛':'Rin Hojo','北条豪':'Go Hojo','坂本':'Sakamoto','城島俊也':'Toshiya Joshima','大宮智史':'Satoshi Omiya','奥山広也':'Hiroya Okuyama',
'宮口':'Miyaguchi','小早川':'Kobayakawa','小柏カイ':'Kai Kogashiwa','小柏健':'Ken Kogashiwa','岩城清次':'Seiji Iwaki','岩瀬恭子':'Kyoko Iwase','川井淳郎':'Atsuro Kawai',
'庄司慎吾':'Shingo Shoji','御木':'Miki','星野好造':'Kozo Hoshino','末次トオル':'Toru Suetsugu','東京から来た二人':'Les deux venus de Tokyo','東堂':'Todo','松本修一':'Shuichi Matsumoto',
'武内樹':'Itsuki Takeuchi','池田竜次':'Ryuji Ikeda','池谷浩一郎':'Koichiro Iketani','沙雪':'Sayuki','皆川英雄':'Hideo Minagawa','秋山和美':'Kazumi Akiyama','秋山延彦':'Nobuhiko Akiyama',
'秋山渉':'Wataru Akiyama','立花祐一':'Yuichi Tachibana','緒美':'Itsumi','舘智幸':'Tomoyuki Tachi','茂木なつき':'Natsuki Mogi','藤原拓海':'Takumi Fujiwara','藤原文太':'Bunta Fujiwara',
'鈴木政志':'Masashi Suzuki','須藤京一':'Kyoichi Sudo','高橋啓介':'Keisuke Takahashi','高橋涼介':'Ryosuke Takahashi','８５レビン':'AE85 Levin','８６トレノ':'AE86 Trueno',
'８６トレノ２ドア':'AE86 Trueno 2 portes','８６レビン':'AE86 Levin','ＧＲスープラ':'GR Supra','Ｈｏｎｄａ車':'Honda','ＭＡＺＤＡ車':'Mazda','ＭＩＴＳＵＢＩＳＨＩ車':'Mitsubishi',
'ＮＩＳＳＡＮ車':'Nissan','ＰＯＲＳＣＨＥ車':'Porsche','ＳＵＢＡＲＵ車':'Subaru','ＳＵＺＵＫＩ車':'Suzuki','ＴＯＹＯＴＡ車':'Toyota','オンラインバトル':'duel en ligne',
'店内バトル':'duel en salle','タイムトライアル':'contre-la-montre','テクニカル':'Technique','高速':'Vitesse','チューニング':'Préparation','ＡＲ':'All-round','ＤＨ':'Descente','ＨＣ':'Montée',
'一流のロータリー':'Rotatif de haut vol','普通の魔法':'Magie ordinaire'}
def nom(s):
    return NOMS.get(s) or unicodedata.normalize('NFKC', s)
