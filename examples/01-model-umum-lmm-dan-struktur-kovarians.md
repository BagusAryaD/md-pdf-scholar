# Modul 1: *Linear Mixed Models* (LMM), Komponen Ragam, dan BLUP

## Subtopik 1.1: Model Umum LMM, Asumsi Distribusi, Struktur Kovarians $\mathbf{V}_i$, dan *Fixed* vs *Random Effects*

**Sumber utama:** `demidenko-2013` (*Mixed Models: Theory and Applications with R*, Bab 1 Bagian 1.1 sampai 1.2 PDF hlm. 33 sampai 36, serta Bab 2 Bagian 2.2.1 PDF hlm. 75 sampai 77).

---

### 1. Definisi Formal Model Umum LMM dan Asumsi Distribusi

Menurut `demidenko-2013` (Bab 2 Bagian 2.2.1, PDF hlm. 75 sampai 77, Persamaan 2.5), model *linear mixed effects* (LME) atau *linear mixed models* (LMM) dalam bentuk klasik Laird dan Ware (1982) untuk klaster (sekolah) ke-$i$ dinyatakan sebagai:

$$
\mathbf{y}_i = \mathbf{X}_i \boldsymbol{\beta} + \mathbf{Z}_i \mathbf{b}_i + \boldsymbol{\epsilon}_i, \qquad i = 1, \dots, M
$$

Keterangan simbol dan dimensi:
- $i \in \{1, \dots, M\}$: indeks klaster (pada PISA: sekolah ke-$i$ dari total $M$ sekolah).
- $n_i$: jumlah pengamatan di dalam klaster ke-$i$ (jumlah siswa yang diuji di sekolah ke-$i$), dengan total seluruh siswa $N = \sum_{i=1}^M n_i$.
- $\mathbf{y}_i \in \mathbb{R}^{n_i \times 1}$: vektor variabel respon (skor sains seluruh $n_i$ siswa di sekolah ke-$i$).
- $\mathbf{X}_i \in \mathbb{R}^{n_i \times p}$: matriks desain prediktor untuk *fixed effects* di sekolah ke-$i$, dengan $p$ adalah jumlah parameter *fixed effects* (termasuk kolom angka $1$ untuk intersep).
- $\boldsymbol{\beta} \in \mathbb{R}^{p \times 1}$: vektor parameter *fixed effects* (parameter rata-rata populasi yang sama untuk semua sekolah).
- $\mathbf{Z}_i \in \mathbb{R}^{n_i \times q}$: matriks desain prediktor untuk *random effects* di sekolah ke-$i$, dengan $q$ adalah jumlah komponen *random effects* per sekolah (biasanya berupa subset kolom dari $\mathbf{X}_i$, misalnya hanya kolom $1$ untuk *random intercept* saja sehingga $q = 1$).
- $\mathbf{b}_i \in \mathbb{R}^{q \times 1}$: vektor *random effects* khusus sekolah ke-$i$ yang tidak teramati (menyatakan simpangan parameter sekolah ke-$i$ dari rata-rata populasi).
- $\boldsymbol{\epsilon}_i \in \mathbb{R}^{n_i \times 1}$: vektor galat acak level individu (level-1) untuk $n_i$ siswa di sekolah ke-$i$.

> **Catatan padanan notasi dengan `demidenko-2013` (Bab 2 Bagian 2.2.1, PDF hlm. 75 sampai 77):**
> Di dalam buku `demidenko-2013`, simbol yang dipakai sedikit berbeda dari notasi yang umum digunakan pada literatur MERF (`hajjem-2014`) dan catatan skripsi ini:
>
> | Makna | Notasi Catatan & MERF | Notasi `demidenko-2013` |
> |---|---|---|
> | Jumlah klaster (sekolah) | $M$ | $N$ |
> | Total pengamatan (siswa) | $N = \sum_{i=1}^M n_i$ | $N_T = \sum_{i=1}^N n_i$ |
> | Jumlah *fixed effects* | $p$ | $m$ |
> | Jumlah *random effects* | $q$ | $k$ |
> | Matriks kovarians *random effects* (tak terskala) | $\mathbf{D} = \operatorname{Cov}(\mathbf{b}_i)$ | $\mathbf{D}_* = \sigma^2 \mathbf{D}_{\text{scaled}}$ |
>
> Pada `demidenko-2013` (Persamaan 2.7, PDF hlm. 76), matriks $\mathbf{D}$ diartikan sebagai matriks kovarians *terskala* ($\mathbf{D}_{\text{scaled}} = \sigma^{-2}\mathbf{D}_*$) agar $\sigma^2$ bisa difaktorkan keluar saat menurunkan *log-likelihood*. Di catatan ini, kita memakai notasi **tak terskala** $\mathbf{D} = \operatorname{Cov}(\mathbf{b}_i)$ dan $\mathbf{R}_i = \operatorname{Cov}(\boldsymbol{\epsilon}_i)$ agar langsung seragam dengan rumus HLM dan `merf.py` (`hajjem-2014`).

#### Asumsi Distribusi LMM Normal

Berdasarkan `demidenko-2013` (Bab 2 Bagian 2.2.1, PDF hlm. 75 sampai 77), asumsi dasar LMM normal meliputi empat hal:

1. **Distribusi *random effects*:** untuk setiap sekolah $i = 1, \dots, M$,
   $$
   \mathbf{b}_i \overset{\text{iid}}{\sim} \mathcal{N}_q(\mathbf{0}, \mathbf{D})
   $$
   dengan $\mathbf{D} \in \mathbb{R}^{q \times q}$ adalah matriks kovarians *random effects* yang simetris dan semidefinit positif (atau definit positif).
2. **Distribusi galat level-1:** untuk setiap sekolah $i = 1, \dots, M$,
   $$
   \boldsymbol{\epsilon}_i \overset{\text{indep}}{\sim} \mathcal{N}_{n_i}(\mathbf{0}, \mathbf{R}_i)
   $$
   Pada model LMM standar (`demidenko-2013`, Bab 2 Bagian 2.2.1, PDF hlm. 75 dan 77), komponen galat antar siswa dalam satu sekolah diasumsikan independen bersyarat dan homoskedastis sehingga $\mathbf{R}_i = \sigma^2 \mathbf{I}_{n_i}$, dengan $\sigma^2 > 0$ adalah ragam galat dalam sekolah (*within-cluster variance*).
3. **Independensi antara *random effects* dan galat:** vektor $\mathbf{b}_i$ dan $\boldsymbol{\epsilon}_i$ saling independen untuk setiap $i$, sehingga $\operatorname{Cov}(\mathbf{b}_i, \boldsymbol{\epsilon}_i) = \mathbf{0}_{q \times n_i}$.
4. **Independensi antar klaster:** seluruh pasangan vektor acak $\{\mathbf{b}_i, \boldsymbol{\epsilon}_i\}$ dari sekolah berbeda ($i \neq i'$) saling independen, sehingga $\operatorname{Cov}(\mathbf{b}_i, \mathbf{b}_{i'}) = \mathbf{0}$, $\operatorname{Cov}(\boldsymbol{\epsilon}_i, \boldsymbol{\epsilon}_{i'}) = \mathbf{0}$, dan $\operatorname{Cov}(\mathbf{b}_i, \boldsymbol{\epsilon}_{i'}) = \mathbf{0}$.

---

### 2. Ilustrasi Eksplisit Isi Matriks dan Vektor

Agar setiap dimensi langsung terbayang, misalkan **Sekolah ke-$i$** memiliki $n_i = 3$ siswa ($j = 1, 2, 3$) dengan satu variabel prediktor siswa $x_{ij}$ (misalnya indeks status sosial ekonomi ESCS).

#### Kasus A: Model *Random Intercept* dan *Random Slope* ($p = 2, q = 2$)

Model untuk tiap siswa adalah $y_{ij} = (\beta_0 + b_{i0}) + (\beta_1 + b_{i1})x_{ij} + \epsilon_{ij}$. Dalam bentuk matriks untuk 3 siswa di sekolah ke-$i$:

$$
\underbrace{\begin{pmatrix} y_{i1} \\ y_{i2} \\ y_{i3} \end{pmatrix}}_{\mathbf{y}_i \in \mathbb{R}^{3 \times 1}}
=
\underbrace{\begin{pmatrix} 1 & x_{i1} \\ 1 & x_{i2} \\ 1 & x_{i3} \end{pmatrix}}_{\mathbf{X}_i \in \mathbb{R}^{3 \times 2}}
\underbrace{\begin{pmatrix} \beta_0 \\ \beta_1 \end{pmatrix}}_{\boldsymbol{\beta} \in \mathbb{R}^{2 \times 1}}
+
\underbrace{\begin{pmatrix} 1 & x_{i1} \\ 1 & x_{i2} \\ 1 & x_{i3} \end{pmatrix}}_{\mathbf{Z}_i \in \mathbb{R}^{3 \times 2}}
\underbrace{\begin{pmatrix} b_{i0} \\ b_{i1} \end{pmatrix}}_{\mathbf{b}_i \in \mathbb{R}^{2 \times 1}}
+
\underbrace{\begin{pmatrix} \epsilon_{i1} \\ \epsilon_{i2} \\ \epsilon_{i3} \end{pmatrix}}_{\boldsymbol{\epsilon}_i \in \mathbb{R}^{3 \times 1}}
$$

Isi matriks kovarians $\mathbf{D} \in \mathbb{R}^{2 \times 2}$ dan $\mathbf{R}_i \in \mathbb{R}^{3 \times 3}$ adalah:

$$
\mathbf{D} = \operatorname{Cov}(\mathbf{b}_i) =
\begin{pmatrix}
\tau_{00} & \tau_{01} \\
\tau_{01} & \tau_{11}
\end{pmatrix}
=
\begin{pmatrix}
\operatorname{Var}(b_{i0}) & \operatorname{Cov}(b_{i0}, b_{i1}) \\
\operatorname{Cov}(b_{i1}, b_{i0}) & \operatorname{Var}(b_{i1})
\end{pmatrix},
\qquad
\mathbf{R}_i = \sigma^2 \mathbf{I}_3 =
\begin{pmatrix}
\sigma^2 & 0 & 0 \\
0 & \sigma^2 & 0 \\
0 & 0 & \sigma^2
\end{pmatrix}
$$

#### Kasus B: Model *Random Intercept* Saja ($p = 2, q = 1$)

Jika hanya intersep yang bervariasi antar sekolah sedangkan kemiringan (*slope*) ESCS sama di semua sekolah ($y_{ij} = (\beta_0 + b_{i0}) + \beta_1 x_{ij} + \epsilon_{ij}$), maka matriks $\mathbf{Z}_i$ hanya berisi satu kolom angka $1$, vektor $\mathbf{b}_i$ menjadi skalar, dan $\mathbf{D}$ berukuran $1 \times 1$:

$$
\mathbf{Z}_i = \mathbf{1}_3 = \begin{pmatrix} 1 \\ 1 \\ 1 \end{pmatrix} \in \mathbb{R}^{3 \times 1}, \qquad
\mathbf{b}_i = (b_{i0}) \in \mathbb{R}^{1 \times 1}, \qquad
\mathbf{D} = (\tau_0^2) \in \mathbb{R}^{1 \times 1}
$$

#### Bentuk Tumpuk Seluruh Sekolah (*Long Notation*)

Jika seluruh $M$ sekolah ditumpuk menjadi satu persamaan (`demidenko-2013`, Bab 2 Bagian 2.2.1, PDF hlm. 76 sampai 77, Persamaan 2.8 sampai 2.13), diperoleh:

$$
\mathbf{y} = \mathbf{X}\boldsymbol{\beta} + \mathbf{Z}\mathbf{b} + \boldsymbol{\epsilon}
$$

Untuk ilustrasi mini $M = 2$ sekolah, isi matriks tumpukannya adalah:

$$
\mathbf{y} = \begin{pmatrix} \mathbf{y}_1 \\ \mathbf{y}_2 \end{pmatrix}, \quad
\mathbf{X} = \begin{pmatrix} \mathbf{X}_1 \\ \mathbf{X}_2 \end{pmatrix}, \quad
\mathbf{Z} = \begin{pmatrix} \mathbf{Z}_1 & \mathbf{0} \\ \mathbf{0} & \mathbf{Z}_2 \end{pmatrix}, \quad
\mathbf{b} = \begin{pmatrix} \mathbf{b}_1 \\ \mathbf{b}_2 \end{pmatrix}, \quad
\boldsymbol{\epsilon} = \begin{pmatrix} \boldsymbol{\epsilon}_1 \\ \boldsymbol{\epsilon}_2 \end{pmatrix}
$$

Perhatikan bahwa $\mathbf{Z} = \operatorname{diag}(\mathbf{Z}_1, \dots, \mathbf{Z}_M) \in \mathbb{R}^{N \times Mq}$ berbentuk **matriks blok diagonal** karena *random effects* $\mathbf{b}_1$ milik Sekolah 1 hanya memengaruhi siswa Sekolah 1, tidak memengaruhi siswa Sekolah 2.

---

### 3. Penurunan Matematis Distribusi Marginal dan Struktur Kovarians $\mathbf{V}_i$

Dengan memandang $\boldsymbol{\eta}_i = \mathbf{Z}_i \mathbf{b}_i + \boldsymbol{\epsilon}_i$ sebagai galat gabungan (*composite error*, `demidenko-2013`, Bab 1 Bagian 1.1 PDF hlm. 34 dan Bab 2 Bagian 2.2.1 PDF hlm. 77, Persamaan 2.11 sampai 2.12), model LMM dapat ditulis sebagai $\mathbf{y}_i = \mathbf{X}_i\boldsymbol{\beta} + \boldsymbol{\eta}_i$.

#### A. Nilai harapan marginal $\mathbb{E}[\mathbf{y}_i]$

Hitung nilai harapan dari $\mathbf{y}_i = \mathbf{X}_i\boldsymbol{\beta} + \mathbf{Z}_i\mathbf{b}_i + \boldsymbol{\epsilon}_i$ (dengan $\mathbf{X}_i, \mathbf{Z}_i, \boldsymbol{\beta}$ tetap):

$$
\begin{aligned}
\mathbb{E}[\mathbf{y}_i] &= \mathbb{E}[\mathbf{X}_i\boldsymbol{\beta} + \mathbf{Z}_i\mathbf{b}_i + \boldsymbol{\epsilon}_i] \\
&= \mathbb{E}[\mathbf{X}_i\boldsymbol{\beta}] + \mathbb{E}[\mathbf{Z}_i\mathbf{b}_i] + \mathbb{E}[\boldsymbol{\epsilon}_i] && \text{[Sifat 1: kelinearan ekspektasi]} \\
&= \mathbf{X}_i\boldsymbol{\beta} + \mathbf{Z}_i\mathbb{E}[\mathbf{b}_i] + \mathbb{E}[\boldsymbol{\epsilon}_i] && \text{[Sifat 2: ekspektasi konstanta, Sifat 3: matriks konstanta keluar]} \\
&= \mathbf{X}_i\boldsymbol{\beta} + \mathbf{Z}_i\mathbf{0} + \mathbf{0} && \text{[asumsi } \mathbb{E}[\mathbf{b}_i] = \mathbf{0} \text{ dan } \mathbb{E}[\boldsymbol{\epsilon}_i] = \mathbf{0}\text{]} \\
&= \mathbf{X}_i\boldsymbol{\beta}
\end{aligned}
$$

> **Catatan sifat ekspektasi yang dipakai di atas:**
> - **Sifat 1 (kelinearan ekspektasi):** $\mathbb{E}[\mathbf{u} + \mathbf{v} + \mathbf{w}] = \mathbb{E}[\mathbf{u}] + \mathbb{E}[\mathbf{v}] + \mathbb{E}[\mathbf{w}]$.
> - **Sifat 2 (ekspektasi konstanta):** $\mathbb{E}[\mathbf{c}] = \mathbf{c}$ untuk vektor konstanta $\mathbf{c} = \mathbf{X}_i\boldsymbol{\beta}$.
> - **Sifat 3 (matriks konstanta keluar):** $\mathbb{E}[\mathbf{A}\mathbf{u}] = \mathbf{A}\mathbb{E}[\mathbf{u}]$ untuk matriks konstanta $\mathbf{A} = \mathbf{Z}_i$.

#### B. Matriks kovarians marginal $\mathbf{V}_i = \operatorname{Cov}(\mathbf{y}_i)$

Sekarang kita hitung matriks kovarians $\mathbf{V}_i = \operatorname{Cov}(\mathbf{y}_i) \in \mathbb{R}^{n_i \times n_i}$ langkah demi langkah:

$$
\begin{aligned}
\mathbf{V}_i = \operatorname{Cov}(\mathbf{y}_i)
&= \operatorname{Cov}(\mathbf{X}_i\boldsymbol{\beta} + \mathbf{Z}_i\mathbf{b}_i + \boldsymbol{\epsilon}_i) \\
&= \operatorname{Cov}(\mathbf{Z}_i\mathbf{b}_i + \boldsymbol{\epsilon}_i) && \text{[Sifat 4: pergeseran konstanta]} \\
&= \operatorname{Cov}(\mathbf{Z}_i\mathbf{b}_i) + \operatorname{Cov}(\boldsymbol{\epsilon}_i) + \operatorname{Cov}(\mathbf{Z}_i\mathbf{b}_i, \boldsymbol{\epsilon}_i) + \operatorname{Cov}(\boldsymbol{\epsilon}_i, \mathbf{Z}_i\mathbf{b}_i) && \text{[Sifat Kovarians Penjumlahan]} \\
&= \mathbf{Z}_i \operatorname{Cov}(\mathbf{b}_i) \mathbf{Z}_i^\top + \operatorname{Cov}(\boldsymbol{\epsilon}_i) + \mathbf{Z}_i \operatorname{Cov}(\mathbf{b}_i, \boldsymbol{\epsilon}_i) + \operatorname{Cov}(\boldsymbol{\epsilon}_i, \mathbf{b}_i)\mathbf{Z}_i^\top && \text{[Sifat 5: transformasi linear kovarians]} \\
&= \mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top + \mathbf{R}_i + \mathbf{Z}_i \mathbf{0} + \mathbf{0}\mathbf{Z}_i^\top && \text{[asumsi } \mathbf{b}_i \text{ dan } \boldsymbol{\epsilon}_i \text{ independen]} \\
&= \mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top + \mathbf{R}_i
\end{aligned}
$$

> **Catatan sifat kovarians yang dipakai di atas:**
> - **Sifat 4 (pergeseran konstanta):** $\operatorname{Cov}(\mathbf{c} + \mathbf{u}) = \operatorname{Cov}(\mathbf{u})$ karena $\mathbf{X}_i\boldsymbol{\beta}$ adalah vektor konstanta.
> - **Sifat Kovarians Penjumlahan:** untuk dua vektor acak $\mathbf{u}, \mathbf{v} \in \mathbb{R}^{n_i \times 1}$, berlaku $\operatorname{Cov}(\mathbf{u} + \mathbf{v}) = \operatorname{Cov}(\mathbf{u}) + \operatorname{Cov}(\mathbf{v}) + \operatorname{Cov}(\mathbf{u}, \mathbf{v}) + \operatorname{Cov}(\mathbf{v}, \mathbf{u})$.
> - **Sifat 5 (transformasi linear kovarians):** $\operatorname{Cov}(\mathbf{A}\mathbf{u}) = \mathbf{A}\operatorname{Cov}(\mathbf{u})\mathbf{A}^\top$ serta $\operatorname{Cov}(\mathbf{A}\mathbf{u}, \mathbf{v}) = \mathbf{A}\operatorname{Cov}(\mathbf{u}, \mathbf{v})$.

Pada LMM standar dengan $\mathbf{R}_i = \sigma^2 \mathbf{I}_{n_i}$, persamaan di atas menjadi:

$$
\mathbf{V}_i = \mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top + \sigma^2 \mathbf{I}_{n_i}
$$

Karena $\mathbf{b}_i$ dan $\boldsymbol{\epsilon}_i$ berdistribusi normal multivariat dan saling independen, kombinasi linearnya $\mathbf{y}_i = \mathbf{X}_i\boldsymbol{\beta} + \mathbf{Z}_i\mathbf{b}_i + \boldsymbol{\epsilon}_i$ juga berdistribusi **normal multivariat marginal** (`demidenko-2013`, Bab 2 Bagian 2.2.1, PDF hlm. 77, Persamaan 2.14):

$$
\mathbf{y}_i \sim \mathcal{N}_{n_i}(\mathbf{X}_i\boldsymbol{\beta}, \, \mathbf{V}_i), \qquad i = 1, \dots, M
$$

Sementara itu, untuk dua sekolah berbeda ($i \neq i'$), karena $\{\mathbf{b}_i, \boldsymbol{\epsilon}_i\}$ independen dari $\{\mathbf{b}_{i'}, \boldsymbol{\epsilon}_{i'}\}$, maka $\operatorname{Cov}(\mathbf{y}_i, \mathbf{y}_{i'}) = \mathbf{0}_{n_i \times n_{i'}}$. Akibatnya, matriks kovarians total $\mathbf{V} = \operatorname{Cov}(\mathbf{y}) \in \mathbb{R}^{N \times N}$ berbentuk **matriks blok diagonal** (`demidenko-2013`, Bab 2 Bagian 2.2.1, PDF hlm. 77, Persamaan 2.13):

$$
\mathbf{V} =
\begin{pmatrix}
\mathbf{V}_1 & \mathbf{0} & \cdots & \mathbf{0} \\
\mathbf{0} & \mathbf{V}_2 & \cdots & \mathbf{0} \\
\vdots & \vdots & \ddots & \vdots \\
\mathbf{0} & \mathbf{0} & \cdots & \mathbf{V}_M
\end{pmatrix}
$$

#### C. Asal-usul sifat matriks $\mathbf{V}_i$ (simetris dan definit positif)

Mengapa $\mathbf{V}_i = \mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top + \sigma^2 \mathbf{I}_{n_i}$ selalu terjamin memiliki invers $\mathbf{V}_i^{-1}$ dan determinan positif $|\mathbf{V}_i| > 0$?

1. **Simetris ($\mathbf{V}_i^\top = \mathbf{V}_i$):**
   $$
   \begin{aligned}
   \mathbf{V}_i^\top &= (\mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top + \sigma^2 \mathbf{I}_{n_i})^\top \\
   &= (\mathbf{Z}_i^\top)^\top \mathbf{D}^\top \mathbf{Z}_i^\top + \sigma^2 \mathbf{I}_{n_i}^\top && \text{[Sifat Transpos Penjumlahan dan Hasil Kali]} \\
   &= \mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top + \sigma^2 \mathbf{I}_{n_i} = \mathbf{V}_i && \text{[karena } \mathbf{D}^\top = \mathbf{D} \text{ dan } \mathbf{I}_{n_i}^\top = \mathbf{I}_{n_i}\text{]}
   \end{aligned}
   $$
2. **Definit positif ($\mathbf{a}^\top \mathbf{V}_i \mathbf{a} > 0$ untuk setiap vektor $\mathbf{a} \in \mathbb{R}^{n_i \times 1}$ dengan $\mathbf{a} \neq \mathbf{0}$):**
   Ambil sembarang vektor tak nol $\mathbf{a} \in \mathbb{R}^{n_i \times 1}$, lalu definisikan $\mathbf{c} = \mathbf{Z}_i^\top \mathbf{a} \in \mathbb{R}^{q \times 1}$:
   $$
   \begin{aligned}
   \mathbf{a}^\top \mathbf{V}_i \mathbf{a}
   &= \mathbf{a}^\top (\mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top + \sigma^2 \mathbf{I}_{n_i}) \mathbf{a} \\
   &= (\mathbf{Z}_i^\top \mathbf{a})^\top \mathbf{D} (\mathbf{Z}_i^\top \mathbf{a}) + \sigma^2 \mathbf{a}^\top \mathbf{a} && \text{[sifat distributif dan } (\mathbf{Z}_i^\top \mathbf{a})^\top = \mathbf{a}^\top \mathbf{Z}_i\text{]} \\
   &= \underbrace{\mathbf{c}^\top \mathbf{D} \mathbf{c}}_{\ge 0} + \underbrace{\sigma^2 \|\mathbf{a}\|^2}_{> 0} > 0
   \end{aligned}
   $$
   Perhatikan kekuatan bukti ini: meskipun $\mathbf{D}$ hanya semidefinit positif (bahkan jika $\mathbf{D} = \mathbf{0}$ saat tidak ada variasi antar sekolah), selama ragam galat individu $\sigma^2 > 0$, suku $\sigma^2 \|\mathbf{a}\|^2$ selalu positif ketat sehingga $\mathbf{V}_i$ **selalu definit positif**, selalu dapat diinvers, dan $|\mathbf{V}_i| > 0$.

---

### 4. Perbandingan *Fixed Effects* (Variabel *Dummy* Sekolah) vs *Random Effects*

Pada data siswa yang bersarang dalam $M$ sekolah, muncul pertanyaan klasik: *mengapa kita tidak cukup memasukkan $M$ variabel dummy sekolah ke dalam regresi OLS biasa?*

`demidenko-2013` (Bab 1 Bagian 1.2, PDF hlm. 34 sampai 35, Persamaan 1.6 sampai 1.8, serta Bab 2 Bagian 2.1, PDF hlm. 75, Problem 1) membedakan secara tegas antara model **ANOVA / *fixed effects*** dan model **VARCOMP / *random effects***:

- **Pendekatan *Fixed Effects* (variabel *dummy* sekolah):**
  $$
  y_{ij} = \alpha_i + \beta_1 x_{ij} + \epsilon_{ij}, \qquad \epsilon_{ij} \overset{\text{iid}}{\sim} \mathcal{N}(0, \sigma^2)
  $$
  Setiap sekolah $i = 1, \dots, M$ diberi satu parameter konstanta tetap $\alpha_i$ melalui kolom $0/1$ (*dummy*) di matriks $\mathbf{X}$.
- **Pendekatan *Random Effects* (LMM):**
  $$
  y_{ij} = \beta_0 + \beta_1 x_{ij} + b_i + \epsilon_{ij}, \qquad b_i \overset{\text{iid}}{\sim} \mathcal{N}(0, \tau_0^2), \quad \epsilon_{ij} \overset{\text{iid}}{\sim} \mathcal{N}(0, \sigma^2)
  $$
  Efek tiap sekolah dianggap sebagai realisasi acak dari distribusi populasi $\mathcal{N}(0, \tau_0^2)$.

Perbedaan matematis dan metodologis keduanya dirangkum pada tabel berikut:

| Aspek | *Fixed Effects* (Variabel *Dummy* Sekolah) | *Random Effects* (LMM) |
|---|---|---|
| **Status efek sekolah** | Konstanta tetap $\alpha_1, \dots, \alpha_M$ | Variabel acak $b_i \sim \mathcal{N}(0, \tau_0^2)$ |
| **Jumlah parameter intersep** | $M$ parameter (pada PISA Indonesia $M \approx 400$ sekolah, menghabiskan ratusan derajat bebas) | Hanya **2 parameter**: rata-rata populasi $\beta_0$ dan ragam antar sekolah $\tau_0^2$ |
| **Prediktor level sekolah (level-2)** | **Tidak dapat diestimasi** karena variabel level sekolah (seperti status negeri/swasta atau rasio guru-siswa) kolinear sempurna dengan gabungan kolom *dummy* sekolah | **Dapat diestimasi langsung** sebagai bagian dari $\mathbf{X}_i\boldsymbol{\beta}$ |
| **Generalisasi ke sekolah baru** | Hanya berlaku untuk $M$ sekolah spesifik di dalam sampel | Berlaku untuk populasi sekolah tempat sampel $M$ sekolah ditarik |
| **Korelasi dalam klaster dan *shrinkage*** | Pengamatan dalam sekolah dianggap independen bersyarat $\alpha_i$, tanpa *shrinkage* (sekolah dengan sedikit siswa mendapat dugaan $\hat{\alpha}_i$ yang sangat bising) | Secara eksplisit memodelkan korelasi antar siswa dalam sekolah melalui $\mathbf{V}_i$, dan prediksi BLUP $\hat{b}_i$ mengalami *shrinkage* menuju $0$ pada sekolah berukuran kecil |

Kesimpulan praktisnya: untuk data PISA 2025 yang terdiri atas ratusan sekolah sampel dan memuat prediktor level sekolah, pendekatan *dummy* (*fixed effects*) memboroskan ratusan parameter dan menghancurkan identifiabilitas variabel level sekolah, sedangkan *random effects* (LMM maupun MERF) menangkap heterogenitas antar sekolah secara hemat parameter dan tetap memungkinkan estimasi efek variabel level sekolah.

---

### 5. Contoh Numerik Mini: Membentuk Matriks $\mathbf{V}_i$ Langkah demi Langkah

#### Contoh A: Model *Random Intercept* Saja ($n_i = 3$ siswa, $q = 1$)

Misalkan satu sekolah memiliki $n_i = 3$ siswa dengan model $y_{ij} = \beta_0 + \beta_1 x_{ij} + b_{i0} + \epsilon_{ij}$. Diketahui ragam *random intercept* antar sekolah $\tau_0^2 = 40$ dan ragam galat dalam sekolah $\sigma^2 = 60$.

**Langkah 1: Tuliskan rumus simbolik umum**
$$
\mathbf{V}_i = \mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top + \sigma^2 \mathbf{I}_{n_i}
$$

**Langkah 2: Petakan setiap simbol ke contoh**
- $n_i = 3$, sehingga $\mathbf{I}_{n_i} = \mathbf{I}_3 \in \mathbb{R}^{3 \times 3}$.
- $\mathbf{Z}_i = \mathbf{1}_3 = \begin{pmatrix} 1 \\ 1 \\ 1 \end{pmatrix} \in \mathbb{R}^{3 \times 1}$, dan transposnya $\mathbf{Z}_i^\top = \begin{pmatrix} 1 & 1 & 1 \end{pmatrix} \in \mathbb{R}^{1 \times 3}$.
- $\mathbf{D} = (\tau_0^2) = (40) \in \mathbb{R}^{1 \times 1}$.
- $\sigma^2 = 60$.

**Langkah 3: Substitusikan simbol dan angka satu per satu**
$$
\begin{aligned}
\mathbf{V}_i &= \mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top + \sigma^2 \mathbf{I}_3 \\
&= \begin{pmatrix} 1 \\ 1 \\ 1 \end{pmatrix} (40) \begin{pmatrix} 1 & 1 & 1 \end{pmatrix} + 60 \begin{pmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{pmatrix} \\
&= \begin{pmatrix} 40 \\ 40 \\ 40 \end{pmatrix} \begin{pmatrix} 1 & 1 & 1 \end{pmatrix} + \begin{pmatrix} 60 & 0 & 0 \\ 0 & 60 & 0 \\ 0 & 0 & 60 \end{pmatrix} \\
&= \begin{pmatrix} 40 & 40 & 40 \\ 40 & 40 & 40 \\ 40 & 40 & 40 \end{pmatrix} + \begin{pmatrix} 60 & 0 & 0 \\ 0 & 60 & 0 \\ 0 & 0 & 60 \end{pmatrix} \\
&= \begin{pmatrix} 100 & 40 & 40 \\ 40 & 100 & 40 \\ 40 & 40 & 100 \end{pmatrix}
\end{aligned}
$$

Perhatikan struktur hasilnya (`demidenko-2013`, Bab 2 Bagian 2.1, PDF hlm. 73, Persamaan 2.3):
- Setiap elemen **diagonal utama** bernilai $\tau_0^2 + \sigma^2 = 40 + 60 = 100$ (ragam total skor tiap siswa sama).
- Setiap elemen **luar diagonal** bernilai $\tau_0^2 = 40$ (kovarians antar setiap pasangan siswa di sekolah yang sama bernilai konstan). Struktur ini disebut ***compound symmetry*** (simetri majemuk).

#### Contoh B: Model *Random Intercept* dan *Random Slope* ($n_i = 2$ siswa, $q = 2$)

Sekarang misalkan di satu sekolah ada $n_i = 2$ siswa dengan nilai ESCS $x_{i1} = 0$ dan $x_{i2} = 1$. Modelnya memiliki *random intercept* $b_{i0}$ dan *random slope* $b_{i1}$, dengan $\tau_{00} = 40$, $\tau_{01} = 5$, $\tau_{11} = 10$, dan $\sigma^2 = 60$.

**Langkah 1: Rumus simbolik umum**
$$
\mathbf{V}_i = \mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top + \sigma^2 \mathbf{I}_{n_i}
$$

**Langkah 2: Petakan setiap simbol ke contoh**
- $\mathbf{Z}_i = \begin{pmatrix} 1 & x_{i1} \\ 1 & x_{i2} \end{pmatrix} = \begin{pmatrix} 1 & 0 \\ 1 & 1 \end{pmatrix} \in \mathbb{R}^{2 \times 2}$, sehingga $\mathbf{Z}_i^\top = \begin{pmatrix} 1 & 1 \\ 0 & 1 \end{pmatrix}$.
- $\mathbf{D} = \begin{pmatrix} \tau_{00} & \tau_{01} \\ \tau_{01} & \tau_{11} \end{pmatrix} = \begin{pmatrix} 40 & 5 \\ 5 & 10 \end{pmatrix} \in \mathbb{R}^{2 \times 2}$.
- $\sigma^2 \mathbf{I}_2 = 60 \begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix} = \begin{pmatrix} 60 & 0 \\ 0 & 60 \end{pmatrix}$.

**Langkah 3: Hitung $\mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top$ lalu jumlahkan dengan $\sigma^2 \mathbf{I}_2$**
$$
\begin{aligned}
\mathbf{Z}_i \mathbf{D} &= \begin{pmatrix} 1 & 0 \\ 1 & 1 \end{pmatrix} \begin{pmatrix} 40 & 5 \\ 5 & 10 \end{pmatrix} = \begin{pmatrix} 1(40) + 0(5) & 1(5) + 0(10) \\ 1(40) + 1(5) & 1(5) + 1(10) \end{pmatrix} = \begin{pmatrix} 40 & 5 \\ 45 & 15 \end{pmatrix} \\
\mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top &= \begin{pmatrix} 40 & 5 \\ 45 & 15 \end{pmatrix} \begin{pmatrix} 1 & 1 \\ 0 & 1 \end{pmatrix} = \begin{pmatrix} 40(1) + 5(0) & 40(1) + 5(1) \\ 45(1) + 15(0) & 45(1) + 15(1) \end{pmatrix} = \begin{pmatrix} 40 & 45 \\ 45 & 60 \end{pmatrix} \\
\mathbf{V}_i &= \mathbf{Z}_i \mathbf{D} \mathbf{Z}_i^\top + \sigma^2 \mathbf{I}_2 = \begin{pmatrix} 40 & 45 \\ 45 & 60 \end{pmatrix} + \begin{pmatrix} 60 & 0 \\ 0 & 60 \end{pmatrix} = \begin{pmatrix} 100 & 45 \\ 45 & 120 \end{pmatrix}
\end{aligned}
$$

Perhatikan perbedaannya dengan Contoh A: begitu ada *random slope*, ragam marginal siswa menjadi **heteroskedastis** (bergantung pada nilai $x_{ij}$: siswa 1 dengan $x_{i1} = 0$ memiliki ragam $100$, sedangkan siswa 2 dengan $x_{i2} = 1$ memiliki ragam $120$), dan kovarians antar siswa tidak lagi konstan melainkan bergantung pada nilai $x$ kedua siswa tersebut.

---

### 6. Koneksi ke Skripsi

1. **Pada model pembanding HLM (`WeMix`):** spesifikasi model dua level siswa dalam sekolah untuk skor sains PISA 2025 mengikuti persis bentuk $\mathbf{y}_i = \mathbf{X}_i\boldsymbol{\beta} + \mathbf{Z}_i\mathbf{b}_i + \boldsymbol{\epsilon}_i$, dengan $\mathbf{X}_i$ memuat seluruh prediktor level siswa dan level sekolah, serta $\mathbf{Z}_i = \mathbf{1}_{n_i}$ (*random intercept* sekolah).
2. **Pada model utama MERF (`merf.py`, `hajjem-2014`, Bagian 2, PDF hlm. 3 sampai 4, Persamaan 1):** MERF mempertahankan **bagian *random effects* dan struktur kovarians yang persis sama**, dan hanya mengganti bagian *fixed effects* linear $\mathbf{X}_i\boldsymbol{\beta}$ dengan fungsi non-linear *random forest* $f(\mathbf{X}_i)$:
   $$
   \mathbf{y}_i = f(\mathbf{X}_i) + \mathbf{Z}_i\mathbf{b}_i + \boldsymbol{\epsilon}_i, \qquad \mathbf{V}_i = \mathbf{Z}_i\mathbf{D}\mathbf{Z}_i^\top + \sigma^2\mathbf{I}_{n_i}
   $$
   Dengan demikian, seluruh pemahaman tentang $\mathbf{Z}_i$, $\mathbf{D}$, $\mathbf{R}_i$, dan $\mathbf{V}_i$ di subtopik ini terbawa utuh sampai ke algoritma EM di `merf.py`.

---

### 7. Latihan Cek Pemahaman (Subtopik 1.1)

1. **(Hitung mini):** Pada model *random intercept* saja ($q = 1$) untuk sebuah sekolah dengan $n_i = 2$ siswa, diketahui $\mathbf{D} = (\tau_0^2) = (25)$ dan $\sigma^2 = 75$. Dengan menuliskan rumus simbolik $\mathbf{V}_i = \mathbf{Z}_i\mathbf{D}\mathbf{Z}_i^\top + \sigma^2\mathbf{I}_{n_i}$ dan pemetaan simbolnya terlebih dahulu, tentukan isi matriks $\mathbf{V}_i \in \mathbb{R}^{2 \times 2}$. Berapakah ragam skor masing-masing siswa, dan berapakah kovarians antara siswa 1 dan siswa 2?
2. **(Konseptual):** Misalkan pada data PISA 2025 Anda ingin mengestimasi pengaruh variabel level sekolah seperti status sekolah (negeri vs swasta) terhadap skor sains siswa. Jelaskan singkat mengapa variabel status sekolah tersebut **tidak dapat diestimasi** jika efek sekolah dimodelkan menggunakan variabel *dummy* (*fixed effects*), tetapi **dapat diestimasi** jika efek sekolah dimodelkan sebagai *random effects* pada LMM.
