# kvarti

[![check](https://github.com/karsawave/kvarti/actions/workflows/check.yml/badge.svg)](https://github.com/karsawave/kvarti/actions/workflows/check.yml)
[![release](https://img.shields.io/github/v/release/karsawave/kvarti)](https://github.com/karsawave/kvarti/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[English](README.md) · **Bahasa Indonesia**

kvarti (Karsa Wave Article) merencanakan, menulis, dan memeriksa artikel untuk blog atau website apa pun, dalam bahasa apa pun. kvarti mencari hal yang bisa disampaikan artikel Anda tetapi belum ada di artikel lain, menulisnya seperti copywriter profesional, lalu menyiapkan semua isian CMS: judul, excerpt, tags, slug, meta title dan description, Open Graph, FAQ, dan JSON-LD.

kvarti tidak pernah mengarang pengalaman, angka, atau kutipan. Bahan yang kurang ditandai jelas, dan artikel belum berstatus `ready` sampai Anda mengisinya. kvarti tidak menjanjikan peringkat, lolos AdSense, atau dikutip AI.

## Pasang

Claude Code, sudah termasuk subagent `kvarti-writer`:

```
/plugin marketplace add karsawave/kvarti
/plugin install kvarti@kvarti
```

Dari hasil clone, atau untuk agent lain, salin `skills/kvarti` ke folder yang dibaca agent Anda (`~/.claude/skills/`, `~/.agents/skills/`). Untuk Claude Code, salin juga `agents/kvarti-writer.md` ke `~/.claude/agents/`.

Untuk Claude.ai, unduh `kvarti.skill` dari [Releases](https://github.com/karsawave/kvarti/releases) lalu unggah di Settings, Skills.

Riset pasar dan cek fakta butuh akses pencarian web. Pemeriksanya butuh Python 3.8 atau lebih baru, tanpa paket tambahan.

## Pakai

```
/kvarti cara memilih hosting untuk toko kecil    dari ide sampai artikel jadi
/kvarti meta post.md                             hanya metadata untuk artikel yang sudah ada
/kvarti perbarui post.md                         periksa dan perbarui artikel lama
/kvarti periksa articles/artikel-saya            periksa sebelum terbit
/kvarti atur                                     simpan gaya dan aturan situs Anda
```

Permintaan biasa juga bisa. Secara default kvarti berhenti sekali untuk menunjukkan brief berisi sudut pandang dan outline. Bilang "langsung tulis" untuk melewatinya.

Hasilnya `article.md` dan `meta.json` di `articles/<slug>/`. Lihat [contohnya](skills/kvarti/examples/meta-keywords/article.md).

## Sesuaikan dengan situs Anda

`.kvarti.json` di folder kerja bersifat opsional. Isinya data situs, gaya bahasa, kata yang dihindari, batas panjang, aturan redaksi, titik berhenti, dan tab CMS. Mulai dari contoh yang [ringan](skills/kvarti/assets/profile.example.json) atau yang [ketat](skills/kvarti/assets/profile.strict.example.json). Batas yang Anda tulis di sana menahan status `ready`; batas bawaan hanya memberi peringatan.

| Setelan | Efek |
|---|---|
| `voice.avoid` | Kata atau karakter yang tidak boleh muncul |
| `voice.exact_case` | Kata yang huruf kapitalnya selalu seperti ini |
| `limits` | `[minimum, maksimum]` per isian, `null` berarti tanpa batas |
| `rules` | Aturan redaksi dengan kata Anda sendiri, diikuti saat menulis |
| `checkpoints` | `[]` tidak berhenti, `["market", "outline"]` berhenti dua kali |
| `output.cms_fields` | Tab dan label CMS Anda, supaya mudah disalin per isian |

Pemeriksanya bisa dijalankan sendiri:

```
python -I skills/kvarti/scripts/check_article.py <folder artikel> [--profile FILE]
```

## Skill terkait

kvarti bisa dipakai sendiri. Skill lain dari keluarga yang sama ini opsional, masing-masing di repo sendiri:

| Skill | Kegunaan |
|---|---|
| [kwav](https://github.com/karsawave/kwav) | Mengaudit seluruh proyek atau satu bidang, termasuk SEO di kode situs |
| [kvidi](https://github.com/karsawave/kvidi) | Video, demo aplikasi, dan tutorial |
| [GuShot](https://github.com/karsawave/gushot) | Screenshot untuk buku panduan dan tutorial |
| [kvgate](https://github.com/karsawave/kvgate) | Verdict atas perubahan sebelum merge atau deploy |
| [kvemo](https://github.com/karsawave/kvemo) | Riwayat temuan audit |
| [kvmap](https://github.com/karsawave/kvmap) | Apa saja yang terkena perubahan sebuah fungsi atau file |

## Berkontribusi

Aturan kerja dan perintah test ada di [AGENTS.md](AGENTS.md). Bug dan ide masuk ke [issues](https://github.com/karsawave/kvarti/issues/new/choose). Perubahan per versi: [CHANGELOG.md](CHANGELOG.md).

## Lisensi

[MIT](LICENSE)
