# Dokumentasi AWS CloudFormation (Bahasa Indonesia)

Dokumentasi praktis AWS CloudFormation: konsep, anatomi template YAML/JSON,
Parameters, Mappings, Conditions, Resources, Outputs, intrinsic function,
pseudo parameter, lifecycle stack, change set, drift, rollback, nested stack,
cross-stack reference, custom resource, IAM, best practice, troubleshooting,
cleanup, contoh hemat siap pakai, dan **inventaris lengkap seluruh resource
type resmi per service** (lihat bagian terakhir).

Sumber kebenaran dokumen ini adalah dokumentasi resmi AWS:

- User Guide: <https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html>
- Template Reference (semua resource type):
  <https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-template-resource-type-ref.html>
- Intrinsic function reference:
  <https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/intrinsic-function-reference.html>
- Best practices:
  <https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/best-practices.html>

Bila ada perbedaan antara dokumen ini dan dokumentasi resmi AWS, yang berlaku
adalah dokumentasi resmi AWS. Harga, kuota, dan ketersediaan resource berubah
per Region dan waktu; selalu cek sebelum deploy.

## Cara mencari per service / resource / properti

Di situsnya (<https://fajarmelfiano.github.io/docs-cloudformation/>) ada empat tab
utama dan pencarian cepat (`/` atau `Ctrl+K` di desktop):

- **Cari Service (323):** ketik service atau resource (`EC2`, `vpc`, `EC2::vpc`,
  `AWS::EC2::VPC`); hasil resource langsung membuka detail internal, hasil
  service bisa dibuka daftar resource-nya langsung di tempat atau dilompat ke
  inventaris.
- **Cari Resource (2.002), Properti, dan Istilah:** ketik nama resource
  (`Bucket`, `Instance`, `Function`), type lengkap (`AWS::EC2::VPC`), nama
  properti lintas semua resource (mis. `CidrBlock`, `BucketEncryption`,
  `MasterUserPassword`), atau istilah CloudFormation (`write-only`, `drift`,
  `rollback`). Klik resource untuk membuka **detail internal** di situs ini:
  ringkasan skema Bahasa Indonesia, tabel properti (tipe, wajib/bersyarat/opsional/
  read-only/create-only/write-only), contoh template YAML lengkap dengan blok
  warna status properti, semuanya dari skema resource provider resmi AWS. Tautan
  ke docs AWS hanya tombol kecil "Sumber resmi AWS" di halaman detail itu.
- **Panduan:** daftar semua 26 bab panduan dari konsep sampai cleanup.
- **Contoh Template:** pratinjau YAML interaktif dan tombol salin untuk 6 contoh
  hemat (VPC, EC2, S3, Lambda, API Gateway, RDS). Semua contoh divalidasi sintaks
  YAML dan `cfn-lint`, tetapi belum dideploy ke akun AWS sungguhan.

Di GitHub, inventaris lengkapnya ada di bagian 26 di bawah; gunakan
Ctrl+F / Cmd+F untuk mencari nama service atau resource type.

## Daftar isi

1. [Konsep inti](#1-konsep-inti)
2. [YAML vs JSON](#2-yaml-vs-json)
3. [Anatomi template](#3-anatomi-template)
4. [Parameters](#4-parameters)
5. [Mappings](#5-mappings)
6. [Conditions](#6-conditions)
7. [Resources dan atribut resource](#7-resources-dan-atribut-resource)
8. [Outputs dan Export](#8-outputs-dan-export)
9. [Intrinsic functions](#9-intrinsic-functions)
10. [Pseudo parameters](#10-pseudo-parameters)
11. [Dynamic references (SSM / Secrets Manager)](#11-dynamic-references-ssm--secrets-manager)
12. [Lifecycle stack](#12-lifecycle-stack)
13. [Change set](#13-change-set)
14. [Drift detection](#14-drift-detection)
15. [Rollback dan kegagalan](#15-rollback-dan-kegagalan)
16. [Nested stack](#16-nested-stack)
17. [Cross-stack reference](#17-cross-stack-reference)
18. [Custom resource dan macro](#18-custom-resource-dan-macro)
19. [IAM, capability, dan keamanan](#19-iam-capability-dan-keamanan)
20. [Best practices](#20-best-practices)
21. [Hemat biaya](#21-hemat-biaya)
22. [Troubleshooting](#22-troubleshooting)
23. [Cleanup: menghapus stack dengan aman](#23-cleanup-menghapus-stack-dengan-aman)
24. [Contoh template hemat di repo ini](#24-contoh-template-hemat-di-repo-ini)
25. [Perintah AWS CLI yang paling sering dipakai](#25-perintah-aws-cli-yang-paling-sering-dipakai)
26. [Inventaris lengkap resource type resmi per service](#26-inventaris-lengkap-resource-type-resmi-per-service)

---

## 1. Konsep inti

CloudFormation adalah layanan Infrastructure as Code (IaC) bawaan AWS.
Kamu menulis **template** (file YAML atau JSON) yang mendeklarasikan resource
yang diinginkan. CloudFormation membaca template itu, lalu membuat,
mengubah, atau menghapus resource agar keadaan nyata sesuai deklarasi.

Istilah yang wajib dibedakan:

| Istilah | Arti |
|---|---|
| Template | File deklarasi (YAML/JSON). Tidak membuat apa pun sampai di-deploy. |
| Stack | Satu instans template yang sudah di-deploy di satu akun + satu Region. Semua resource stack dikelola sebagai satu unit. |
| Resource | Satu benda AWS di dalam stack, mis. satu bucket S3, satu VPC. |
| Logical ID | Nama resource di dalam template, mis. `Bucket`. Unik dalam template, hanya alfanumerik. |
| Physical ID | Nama/ID nyata di AWS, mis. nama bucket atau `i-0123abcd`. Ditentukan AWS bila kamu tidak memaksanya. |
| Change set | Pratinjau perubahan sebelum update stack benar-benar dijalankan. |
| Drift | Selisih antara keadaan nyata resource dan yang dideklarasikan template, biasanya karena diubah manual di console. |
| Nested stack | Stack di dalam stack; template induk memanggil template anak. |
| Export / ImportValue | Cara stack lain memakai nilai Output stack ini (cross-stack reference). |
| Examples | Contoh potongan template; belum tentu siap deploy, sesuaikan dulu nilainya. |
| See also | Tautan resource/panduan terkait untuk dibaca berikutnya. |
| Intrinsic function | Fungsi bawaan yang dihitung saat template dijalankan, mis. `Ref`, `Fn::GetAtt`, `Fn::Sub`, `Fn::If`. |
| Pseudo parameter | Parameter bawaan yang otomatis tersedia (Region, akun, nama stack), diambil via `Ref`, mis. `!Ref AWS::Region`. |
| Rollback | Pengembalian stack ke keadaan stabil sebelumnya saat pembuatan/update gagal. |
| Custom resource | Resource dengan logika buat/ubah/hapus sendiri, biasanya Lambda (`Custom::...`). |

Prinsip kerja yang menentukan semua perilaku CloudFormation:

1. **Deklaratif, bukan imperatif.** Kamu menyatakan hasil akhir, bukan langkah.
   Urutan pembuatan resource dihitung CloudFormation dari ketergantungan
   (dependency) antar-resource.
2. **Stack adalah unit pengelolaan.** Update dan delete bekerja per stack.
   Resource yang dibuat manual di luar stack tidak dikenal CloudFormation.
3. **Idempoten lewat perbandingan keadaan.** Update stack membandingkan
   template baru dengan keadaan stack saat ini, lalu hanya mengubah yang beda.
4. **Region-scoped.** Stack hidup di satu Region. Resource global (IAM, Route 53)
   tetap dibuat lewat stack di Region tertentu, biasanya `us-east-1`.
5. **Gagal di tengah = rollback.** Bila pembuatan/update gagal, CloudFormation
   berusaha mengembalikan stack ke keadaan sebelumnya (lihat bagian 15).

Kapan CloudFormation cocok: infrastruktur murni AWS, ingin tanpa state file
eksternal (state disimpan AWS), ingin change set dan drift bawaan, atau
lingkungan yang melarang tool pihak ketiga. Kapan kurang cocok: multi-cloud,
logika pemrograman kompleks saat menyusun template (itu wilayah CDK, yang pada
akhirnya juga menghasilkan template CloudFormation), atau butuh resource yang
belum didukung CloudFormation (cek inventaris di bagian 26).

## 2. YAML vs JSON

Template yang sama bisa ditulis YAML atau JSON. Keduanya setara secara
kemampuan.

| Aspek | YAML | JSON |
|---|---|---|
| Komentar | Bisa (`#`) | Tidak bisa |
| Intrinsic function | Bentuk pendek: `!Ref Bucket`, `!Sub '...'` | Bentuk panjang: `{"Ref": "Bucket"}` |
| Keterbacaan manusia | Tinggi | Rendah untuk template besar |
| Dihasilkan mesin | Bisa | Paling umum (CDK, SAM, generator) |
| Risiko salah | Indentasi, tipe implisit (`yes`, `on`, tanggal) | Koma/kurung |

Rekomendasi: tulis tangan dengan YAML; terima JSON dari generator apa adanya.

Peringatan YAML yang sering menggigit:

- `AWSTemplateFormatVersion: 2010-09-09` tanpa tanda kutip dibaca YAML sebagai
  tanggal. Selalu kutip: `'2010-09-09'`.
- Nilai seperti `yes`, `no`, `on`, `off` bisa dibaca boolean oleh parser YAML
  lama. Kutip bila maksudnya string.
- Angka dengan nol di depan, mis. `0123`, bisa dibaca oktal. Kutip.
- Indentasi wajib spasi, bukan tab. Satu tab bisa membuat template ditolak.

Contoh yang sama dalam dua format:

```yaml
Resources:
  Bucket:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: !Sub '${AWS::StackName}-data'
```

```json
{
  "Resources": {
    "Bucket": {
      "Type": "AWS::S3::Bucket",
      "Properties": {
        "BucketName": { "Fn::Sub": "${AWS::StackName}-data" }
      }
    }
  }
}
```

## 3. Anatomi template

Semua section tingkat atas, urutan penulisan bebas (urutan di bawah adalah
konvensi yang mudah dibaca). Hanya `Resources` yang wajib.

```yaml
AWSTemplateFormatVersion: '2010-09-09'   # versi format, selalu nilai ini
Description: Penjelasan singkat template # maks 1024 byte

Metadata:        # info tambahan, mis. pengelompokan parameter di console
  AWS::CloudFormation::Interface:
    ParameterGroups:
      - Label: { default: Lingkungan }
        Parameters: [Environment]

Parameters:      # input saat deploy (bagian 4)
  Environment:
    Type: String
    Default: dev

Rules:           # validasi kombinasi parameter sebelum stack dibuat
  CekRegion:
    Assertions:
      - Assert: !Not [!Equals [!Ref 'AWS::Region', eu-west-3]]
        AssertDescription: Template ini tidak untuk eu-west-3

Mappings:        # tabel lookup statis (bagian 5)
  UkuranPerEnv:
    dev:  { InstanceType: t3.micro }
    prod: { InstanceType: t3.large }

Conditions:      # syarat benar/salah (bagian 6)
  IsProd: !Equals [!Ref Environment, prod]

Transform:       # macro, mis. AWS SAM: AWS::Serverless-2016-10-31
  - AWS::Serverless-2016-10-31

Resources:       # WAJIB: resource yang dibuat (bagian 7)
  Bucket:
    Type: AWS::S3::Bucket

Outputs:         # nilai yang ditampilkan / di-export (bagian 8)
  BucketName:
    Value: !Ref Bucket
```

Batas ukuran template yang perlu diketahui:

- Template yang dikirim langsung sebagai body (`--template-body`): maks
  51.200 byte.
- Template di S3 (`--template-url`): maks 1 MB.
- Deskripsi template: maks 1.024 byte.
- Jumlah resource per stack, parameter, output, dan mapping punya kuota
  masing-masing; template raksasa adalah tanda harus dipecah menjadi nested
  stack atau beberapa stack (bagian 16).

## 4. Parameters

Parameter adalah input yang diisi saat stack dibuat/di-update. Parameter
membuat satu template bisa dipakai ulang untuk dev/staging/prod dan banyak
Region tanpa mengubah isi template.

```yaml
Parameters:
  Environment:
    Type: String
    Default: dev
    AllowedValues: [dev, staging, prod]
    Description: Nama lingkungan

  JumlahInstance:
    Type: Number
    Default: 1
    MinValue: 1
    MaxValue: 10

  NamaBucket:
    Type: String
    AllowedPattern: '[a-z0-9][a-z0-9-]{1,61}[a-z0-9]'
    MinLength: 3
    MaxLength: 63
    ConstraintDescription: Huruf kecil, angka, dan tanda hubung saja

  PasswordAdmin:
    Type: String
    NoEcho: true          # nilai disamarkan di console/CLI, tidak ditampilkan
    MinLength: 8

  SubnetIds:
    Type: List<AWS::EC2::Subnet::Id>
    Description: Pilih subnet dari daftar yang ada di akun

  AmiTerbaru:
    Type: AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>
    Default: /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64
```

Atribut parameter:

| Atribut | Fungsi |
|---|---|
| `Type` | Wajib. Lihat tabel tipe di bawah. |
| `Default` | Nilai bila tidak diisi. Tanpa Default, parameter wajib diisi. |
| `AllowedValues` | Daftar nilai yang sah. |
| `AllowedPattern` | Regex yang harus cocok (untuk String). |
| `MinLength` / `MaxLength` | Batas panjang string. |
| `MinValue` / `MaxValue` | Batas angka. |
| `Description` | Penjelasan untuk pengisi. |
| `ConstraintDescription` | Pesan saat nilai melanggar batas. |
| `NoEcho` | Samarkan nilai di console dan output CLI. Bukan enkripsi; nilai tetap bisa terbaca lewat API tertentu oleh yang berizin. Untuk secret sungguhan pakai Secrets Manager / dynamic reference (bagian 11). |

Tipe parameter:

| Tipe | Arti |
|---|---|
| `String` | Teks bebas. |
| `Number` | Angka (integer atau desimal). |
| `List<Number>` | Daftar angka dipisah koma. |
| `CommaDelimitedList` | Daftar string dipisah koma. |
| `AWS::EC2::VPC::Id`, `AWS::EC2::Subnet::Id`, `AWS::EC2::SecurityGroup::Id`, `AWS::EC2::Image::Id`, `AWS::EC2::KeyPair::KeyName`, `AWS::Route53::HostedZone::Id`, dll. | Tipe spesifik AWS: console menampilkan pilihan resource yang benar-benar ada, dan CloudFormation memvalidasi keberadaannya. Bentuk daftarnya `List<AWS::EC2::Subnet::Id>`. |
| `AWS::SSM::Parameter::Name` | Nama parameter SSM; nilainya diambil saat deploy. |
| `AWS::SSM::Parameter::Value<String>` / `Value<List<String>>` / `Value<AWS::EC2::Image::Id>` | Nilai parameter SSM. Ini cara resmi mengambil AMI terbaru tanpa hardcode, lewat path publik AWS seperti contoh di atas. |

Aturan main parameter:

- Parameter tidak bisa memakai intrinsic function di `Default`-nya; Default
  harus nilai literal.
- Mengubah nilai parameter saat update stack sama efeknya dengan mengubah
  template: bisa memicu penggantian (replacement) resource. Selalu lihat
  change set dulu (bagian 13).
- Jangan jadikan secret sebagai parameter biasa. `NoEcho` hanya menyamarkan
  tampilan. Pakai dynamic reference ke Secrets Manager (bagian 11).
- Parameter yang tidak dipakai resource mana pun akan ditolak/diperingatkan
  oleh linter; hapus.

## 5. Mappings

Mapping adalah tabel lookup statis di dalam template: kunci tingkat satu,
kunci tingkat dua, nilai. Dibaca dengan `!FindInMap`.

```yaml
Mappings:
  AmiPerRegion:
    ap-southeast-3:
      AL2023: ami-xxxxxxxxxxxxxxxxx
    us-east-1:
      AL2023: ami-yyyyyyyyyyyyyyyyy
  UkuranPerEnv:
    dev:
      InstanceType: t3.micro
      VolumeGb: '8'
    prod:
      InstanceType: t3.large
      VolumeGb: '50'

Resources:
  Instance:
    Type: AWS::EC2::Instance
    Properties:
      ImageId: !FindInMap [AmiPerRegion, !Ref 'AWS::Region', AL2023]
      InstanceType: !FindInMap [UkuranPerEnv, !Ref Environment, InstanceType]
```

Kapan pakai Mapping vs Parameter:

- Mapping: nilai yang ditentukan penulis template dan jarang berubah,
  mis. ukuran per lingkungan.
- Parameter: nilai yang dipilih pengisi saat deploy.
- Untuk AMI, cara modern bukan Mapping berisi AMI ID (cepat basi), melainkan
  parameter SSM publik (bagian 4). Mapping AMI hanya contoh klasik.

Nilai mapping harus literal (string/angka/daftar); tidak bisa intrinsic
function. Kunci yang tidak ditemukan membuat stack gagal, jadi pastikan semua
kombinasi lingkungan/Region yang dijanjikan benar-benar ada di tabel.

## 6. Conditions

Condition adalah pernyataan benar/salah yang menentukan apakah resource
dibuat, atau nilai properti mana yang dipakai.

```yaml
Parameters:
  Environment:
    Type: String
    AllowedValues: [dev, prod]

Conditions:
  IsProd: !Equals [!Ref Environment, prod]
  IsDev: !Not [!Condition IsProd]
  ProdDanJakarta: !And
    - !Condition IsProd
    - !Equals [!Ref 'AWS::Region', ap-southeast-3]

Resources:
  AlarmCpu:
    Type: AWS::CloudWatch::Alarm
    Condition: IsProd          # hanya dibuat di prod
    Properties:
      # ...

  Instance:
    Type: AWS::EC2::Instance
    Properties:
      InstanceType: !If [IsProd, t3.large, t3.micro]
      # AWS::NoValue menghapus properti sepenuhnya saat kondisi salah:
      KeyName: !If [IsProd, kunci-prod, !Ref 'AWS::NoValue']
```

Function pembentuk condition: `!Equals`, `!Not`, `!And`, `!Or`, dan
`!Condition` untuk merujuk condition lain. `!If` memilih nilai berdasarkan
condition dan hanya boleh dipakai di properti resource, output, metadata
resource, dan update policy.

Peringatan penting:

- Resource yang condition-nya salah tidak dibuat. Resource lain yang
  `!Ref` ke resource itu juga harus diberi condition yang sama, atau deploy
  gagal.
- Mengubah parameter sehingga condition berbalik saat update akan membuat
  atau menghapus resource sungguhan. Lihat change set.
- Condition tidak bisa membaca atribut resource; hanya parameter, pseudo
  parameter, mapping, dan condition lain.

## 7. Resources dan atribut resource

Section `Resources` wajib ada. Setiap resource punya Logical ID (nama kunci),
`Type` berbentuk `AWS::<Service>::<ResourceType>`, dan `Properties` sesuai
skema resource type itu. Daftar lengkap semua `Type` yang sah ada di
bagian 26; properti tiap type ada di halaman resmi masing-masing resource.

```yaml
Resources:
  Bucket:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: !Sub '${AWS::StackName}-data'
      VersioningConfiguration:
        Status: Enabled
```

Selain `Type` dan `Properties`, resource bisa punya atribut:

| Atribut | Fungsi |
|---|---|
| `DependsOn` | Paksa urutan: resource ini dibuat setelah resource lain, dan dihapus sebelumnya. Hanya perlu bila ketergantungan tidak terlihat dari `!Ref`/`!GetAtt`. Contoh klasik: route ke internet gateway butuh `DependsOn` attachment gateway. |
| `Condition` | Resource hanya dibuat bila condition benar. |
| `Metadata` | Data tambahan untuk tool lain, mis. `AWS::CloudFormation::Init` untuk cfn-init di EC2. |
| `CreationPolicy` | Tunggu sinyal sukses (`cfn-signal`) atau jumlah resource ASG sebelum stack dianggap selesai. |
| `UpdatePolicy` | Cara update resource tertentu, terutama rolling update Auto Scaling Group dan snapshot sebelum update RDS/ElastiCache. |
| `DeletionPolicy` | Nasib resource saat stack dihapus atau resource dikeluarkan dari template: `Delete` (default), `Retain` (biarkan hidup, lepas dari stack), `Snapshot` (buat snapshot dulu, untuk EBS/RDS/ElastiCache/Redshift/Neptune/DocDB). |
| `UpdateReplacePolicy` | Nasib resource lama saat update mengharuskan penggantian (replacement): `Delete`, `Retain`, `Snapshot`. Pasang `Retain`/`Snapshot` pada resource berdata. |

Ketergantungan implisit: setiap `!Ref` dan `!GetAtt` ke resource lain membuat
CloudFormation membuat resource yang dirujuk lebih dulu dan menghapusnya
terakhir. Jangan tambahkan `DependsOn` untuk yang sudah implisit; hanya untuk
ketergantungan yang tidak dinyatakan lewat referensi.

Perilaku update per properti ada tiga kelas, dan ini menentukan risiko update:

| Kelas update | Apa yang terjadi pada resource nyata | Risiko & perlindungan |
|---|---|---|
| **No interruption** | Diubah di tempat tanpa menghentikan layanan. | Risiko terendah; tetap periksa change set. |
| **Some interruptions** | Diubah di tempat, tetapi layanan sempat berhenti/restart singkat (mis. ganti instance type EC2). | Jadwalkan di jendela maintenance atau gunakan Multi-AZ/Auto Scaling. |
| **Replacement** | Resource baru dibuat lalu resource lama dihapus (atau sebaliknya). Physical ID berubah. | Risiko tertinggi untuk data (RDS, S3, EBS). Pada skema resmi, properti yang selalu memicu replacement bertanda `create-only`. Lindungi dengan `UpdateReplacePolicy: Retain` atau `Snapshot` + backup. |

Kelas tiap properti tertulis di halaman resmi resource type itu
("Update requires: ..."). Change set menunjukkan resource mana yang akan
diganti sebelum kamu menyetujui (bagian 13).

## 8. Outputs dan Export

Output adalah nilai yang ditampilkan setelah stack selesai: ID, ARN, URL.
Output yang diberi `Export` bisa diimpor stack lain (bagian 17).

```yaml
Outputs:
  BucketName:
    Description: Nama bucket data
    Value: !Ref Bucket
  BucketArn:
    Value: !GetAtt Bucket.Arn
    Export:
      Name: !Sub '${AWS::StackName}-BucketArn'
  UrlApi:
    Condition: IsProd
    Value: !Sub 'https://${Api}.execute-api.${AWS::Region}.${AWS::URLSuffix}/prod'
```

Aturan export yang sering menjebak:

- Nama export harus unik dalam satu akun + Region.
- Selama ada stack lain yang mengimpor export itu, stack pemilik tidak bisa
  dihapus dan nilai export tidak bisa diubah/dihapus. Lepaskan impor dulu.
- Beri awalan nama stack/lingkungan pada nama export agar tidak bentrok
  antar-lingkungan.

## 9. Intrinsic functions

Intrinsic function menghitung nilai saat deploy, untuk nilai yang belum
diketahui saat template ditulis. Bentuk pendek YAML memakai awalan `!`;
bentuk panjang JSON/YAML memakai nama `Fn::...`.

| Function | Bentuk pendek | Fungsi | Contoh |
|---|---|---|---|
| `Ref` | `!Ref X` | Nilai parameter, pseudo parameter, atau physical ID resource. Arti persisnya per resource type tertulis di halaman resminya ("Ref returns ..."). | `!Ref Bucket` |
| `Fn::GetAtt` | `!GetAtt R.Attr` | Atribut resource, mis. ARN, endpoint, DNS. | `!GetAtt Bucket.Arn` |
| `Fn::Sub` | `!Sub '...'` | Substitusi string `${...}`; bisa merujuk parameter, pseudo parameter, dan `Resource.Attr`. `${!Literal}` untuk menulis `${Literal}` apa adanya. | `!Sub '${Environment}-${AWS::AccountId}-data'` |
| `Fn::Join` | `!Join [delim, [..]]` | Gabung daftar jadi string. | `!Join [',', [!Ref A, !Ref B]]` |
| `Fn::Split` | `!Split [delim, str]` | Pecah string jadi daftar. | `!Split [',', !Ref DaftarSubnet]` |
| `Fn::Select` | `!Select [indeks, daftar]` | Ambil elemen ke-indeks (mulai 0). | `!Select [0, !GetAZs '']` |
| `Fn::GetAZs` | `!GetAZs ''` | Daftar Availability Zone di Region stack (string kosong = Region saat ini). | `!GetAZs ''` |
| `Fn::Cidr` | `!Cidr [cidr, jumlah, bit]` | Potong blok CIDR menjadi subnet-subnet. | `!Cidr [!Ref VpcCidr, 4, 8]` |
| `Fn::FindInMap` | `!FindInMap [Map, K1, K2]` | Baca Mapping (bagian 5). | `!FindInMap [Ukuran, dev, InstanceType]` |
| `Fn::ImportValue` | `!ImportValue Nama` | Ambil export stack lain (bagian 17). | `!ImportValue dev-VpcId` |
| `Fn::GetStackOutput` | `!GetStackOutput` | Ambil output stack lain berdasarkan nama/ARN stack, tanpa export. | lihat dokumen resmi |
| `Fn::Base64` | `!Base64 '...'` | Encode Base64, klasik untuk UserData EC2. | `!Base64 \|` lalu skrip |
| `Fn::If` | `!If [Cond, A, B]` | Pilih nilai menurut condition. | `!If [IsProd, t3.large, t3.micro]` |
| `Fn::Equals` / `Fn::And` / `Fn::Or` / `Fn::Not` | `!Equals [A, B]` dst. | Logika condition (bagian 6). | `!Equals [!Ref Env, prod]` |
| `Fn::ForEach` | `!ForEach` | Ulangi potongan template untuk tiap item daftar (butuh transform `AWS::LanguageExtensions`). | lihat dokumen resmi |
| `Fn::Length` | `!Length daftar` | Panjang daftar (butuh `AWS::LanguageExtensions`). | `!Length !Ref SubnetIds` |
| `Fn::ToJsonString` | `!ToJsonString nilai` | Ubah nilai jadi string JSON (butuh `AWS::LanguageExtensions`). | untuk policy dinamis |
| `Fn::Transform` | `!Transform` | Jalankan macro pada potongan template. | bagian 18 |
| Rule functions: `Fn::EachMemberEquals`, `Fn::EachMemberIn`, `Fn::ValueOf`, `Fn::ValueOfAll`, `Fn::RefAll` | (bentuk panjang) | Hanya di dalam section `Rules` untuk validasi parameter. | bagian 3 |

Tempat intrinsic function boleh dipakai: properti resource, output, metadata
resource, update policy, dan pembentukan condition. Tidak boleh di semua
tempat; mis. `Default` parameter dan nilai Mapping harus literal.

Perbandingan cepat tiga function yang paling sering dipakai bersama:

| Kebutuhan | Pakai | Contoh | Catatan penting |
|---|---|---|---|
| Ambil nilai parameter, pseudo parameter, atau identitas utama resource | `!Ref` | `!Ref Vpc` | Arti nilai balik beda per resource (bucket -> nama, SNS -> ARN, VPC -> VPC ID). Cek bagian Return values / sumber resmi. |
| Ambil atribut spesifik selain nilai utama (ARN, DNS, endpoint) | `!GetAtt` | `!GetAtt Database.Endpoint.Address` | Bentuk pendek memakai titik untuk atribut bersarang. Di situs ini daftar GetAtt disimpulkan dari `readOnlyProperties` skema resmi, bukan daftar lengkap AWS. |
| Gabungkan string dengan parameter, pseudo parameter, dan atribut resource | `!Sub` | `!Sub 'arn:${AWS::Partition}:s3:::${Bucket}'` | Lebih ringkas daripada `!Join`; pakai `${!Teks}` untuk menulis karakter `${Teks}` literal. |

## 10. Pseudo parameters

Pseudo parameter adalah nilai yang disediakan CloudFormation, tidak
dideklarasikan di template, dirujuk seperti parameter biasa.

| Pseudo parameter | Isi |
|---|---|
| `AWS::AccountId` | ID akun AWS tempat stack dibuat. |
| `AWS::Region` | Region stack, mis. `ap-southeast-3`. |
| `AWS::Partition` | Partisi AWS: `aws`, `aws-cn`, atau `aws-us-gov`. Wajib dipakai saat menyusun ARN agar template portabel. |
| `AWS::StackName` | Nama stack. |
| `AWS::StackId` | ARN/ID unik stack. |
| `AWS::URLSuffix` | Akhiran domain, umumnya `amazonaws.com`. |
| `AWS::NotificationARNs` | Daftar ARN SNS notifikasi stack. |
| `AWS::NoValue` | Menghapus properti yang bersangkutan; dipakai bersama `!If`. |

Contoh pemakaian yang benar untuk ARN:

```yaml
ManagedPolicyArns:
  - !Sub 'arn:${AWS::Partition}:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole'
```

Hardcode `arn:aws:...`, account ID, dan Region di template adalah sumber
kegagalan saat template dipindah akun/Region. Ganti dengan pseudo parameter.

## 11. Dynamic references (SSM / Secrets Manager)

Dynamic reference mengambil nilai dari SSM Parameter Store atau Secrets
Manager saat deploy, ditulis di dalam string properti:

```yaml
Properties:
  # Nilai parameter SSM biasa
  ImageId: '{{resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64}}'
  # Versi tertentu parameter SSM
  Konfigurasi: '{{resolve:ssm:/app/prod/konfigurasi:3}}'
  # Secret dari Secrets Manager (seluruh secret atau satu field JSON)
  MasterUserPassword: '{{resolve:secretsmanager:prod/db:SecretString:password}}'
  # SecureString SSM
  Token: '{{resolve:ssm-secure:/app/prod/token:1}}'
```

Aturan:

- Nilai secret tidak tertulis di template dan tidak tampil di console stack.
- Dynamic reference tidak bisa dipakai di semua properti; daftar properti yang
  mendukung ada di dokumen resmi. Untuk password RDS, cara yang lebih rapi
  sekarang adalah `ManageMasterUserPassword: true` (lihat
  `examples/rds.yaml`), yang membuat RDS mengelola secret-nya sendiri.
- Mengubah nilai di SSM/Secrets Manager tidak otomatis meng-update stack;
  stack baru mengambil nilai baru saat update berikutnya, dan sebagian
  properti baru berubah bila resource diganti. Rencanakan rotasi dengan sadar.


## 12. Lifecycle stack

### Membuat stack

```bash
aws cloudformation deploy \
  --stack-name dev-vpc \
  --template-file examples/vpc.yaml \
  --parameter-overrides Environment=dev \
  --tags Environment=dev Project=latihan \
  --region ap-southeast-3
```

`aws cloudformation deploy` adalah perintah praktis: membuat stack bila belum
ada, meng-update bila sudah ada, dan diam-diam memakai change set. Perintah
tingkat rendahnya `create-stack` dan `update-stack`.

Pilihan penting saat membuat stack:

- `--capabilities CAPABILITY_IAM` / `CAPABILITY_NAMED_IAM`: pengakuan bahwa
  template membuat resource IAM. Tanpa ini stack yang membuat role/user
  ditolak. `NAMED` wajib bila nama resource IAM ditentukan sendiri.
- `--capabilities CAPABILITY_AUTO_EXPAND`: template memakai macro/transform
  (SAM, nested stack dari template lokal yang di-package, dll.).
- `--enable-termination-protection`: stack tidak bisa dihapus sebelum
  perlindungan dimatikan. Pasang di produksi.
- `--on-failure ROLLBACK | DELETE | DO_NOTHING`: nasib stack bila pembuatan
  gagal. Default `ROLLBACK` (resource yang sempat dibuat dihapus kembali).
  `DO_NOTHING` berguna saat debugging supaya resource gagal bisa diperiksa,
  tetapi jangan lupa membersihkannya.
- `--role-arn`: CloudFormation memakai IAM role ini untuk membuat resource,
  bukan kredensial pemanggil. Ini pola yang benar untuk CI/CD (bagian 19).
- Tag stack diwariskan ke resource yang mendukung tagging. Tag adalah dasar
  laporan biaya; pasang sejak awal.

### Meng-update stack

Update = kirim template dan/atau parameter baru. CloudFormation menghitung
selisihnya dan hanya menyentuh yang berubah. Urutan aman:

1. Ubah template di Git, review seperti kode biasa.
2. Lint dan validasi (bagian 20).
3. Buat change set, baca daftar perubahan, terutama yang bertanda
   **Replacement: True** (bagian 13).
4. Eksekusi change set.
5. Pantau event sampai `UPDATE_COMPLETE`; bila gagal, baca alasan kegagalan
   pertama, bukan yang terakhir (bagian 22).

### Status stack yang penting

| Status | Arti |
|---|---|
| `CREATE_IN_PROGRESS` / `CREATE_COMPLETE` | Pembuatan berjalan / selesai. |
| `CREATE_FAILED` | Pembuatan gagal; lanjut ke rollback. |
| `ROLLBACK_IN_PROGRESS` / `ROLLBACK_COMPLETE` | Menghapus kembali resource yang sempat dibuat; stack gagal dan harus dihapus sebelum nama yang sama dipakai lagi. |
| `UPDATE_IN_PROGRESS` / `UPDATE_COMPLETE` | Update berjalan / selesai. |
| `UPDATE_ROLLBACK_IN_PROGRESS` / `UPDATE_ROLLBACK_COMPLETE` | Update gagal, dikembalikan ke keadaan sebelum update. Stack tetap hidup dengan konfigurasi lama. |
| `UPDATE_ROLLBACK_FAILED` | Rollback update pun gagal; stack macet dan butuh `continue-update-rollback` (bagian 15). |
| `DELETE_IN_PROGRESS` / `DELETE_COMPLETE` | Penghapusan berjalan / selesai. Stack yang sudah `DELETE_COMPLETE` hilang dari daftar default. |
| `DELETE_FAILED` | Ada resource yang tidak bisa dihapus (mis. bucket tidak kosong); perbaiki penyebabnya lalu ulangi delete, atau pertahankan resource itu dengan `--retain-resources`. |
| `IMPORT_IN_PROGRESS` / `IMPORT_COMPLETE` | Resource yang sudah ada sedang diimpor ke stack. |
| `REVIEW_IN_PROGRESS` | Stack baru dibuat dari change set dan belum dieksekusi. |

### Mengimpor resource yang sudah ada

Resource yang terlanjur dibuat manual bisa dimasukkan ke pengelolaan
CloudFormation lewat import (change set bertipe `IMPORT`), asal resource type
mendukung import dan kamu tahu physical ID-nya. Sesudah diimpor, template
harus menggambarkan keadaan resource apa adanya, atau update berikutnya akan
"memperbaiki" perbedaan itu dengan mengubah resource sungguhan. Jalankan drift
detection sesudah import untuk memastikan template dan kenyataan cocok.

### StackSet dan operasi banyak akun/Region

Untuk menyebar stack yang sama ke banyak akun dan Region (mis. baseline
keamanan organisasi), pakai CloudFormation StackSets, idealnya dengan
izin terkelola AWS Organizations. StackSet adalah lapisan di atas stack
biasa; template-nya template CloudFormation yang sama.

## 13. Change set

Change set adalah pratinjau update: CloudFormation menghitung apa yang akan
berubah tanpa menjalankannya. Ini rem pengaman utama sebelum update produksi.

```bash
# 1. Buat change set (belum mengubah apa pun)
aws cloudformation create-change-set \
  --stack-name dev-app \
  --change-set-name naikkan-instance \
  --template-body file://examples/ec2.yaml \
  --parameters ParameterKey=InstanceType,ParameterValue=t3.small \
               ParameterKey=VpcId,UsePreviousValue=true \
               ParameterKey=SubnetId,UsePreviousValue=true \
               ParameterKey=AllowedSshCidr,UsePreviousValue=true \
               ParameterKey=KeyPairName,UsePreviousValue=true \
  --capabilities CAPABILITY_IAM

# 2. Baca isinya: Action Add/Modify/Remove, Replacement True/False/Conditional
aws cloudformation describe-change-set \
  --stack-name dev-app --change-set-name naikkan-instance \
  --query 'Changes[].ResourceChange.{Aksi:Action,Resource:LogicalResourceId,Type:ResourceType,Diganti:Replacement}' \
  --output table

# 3a. Jalankan bila setuju
aws cloudformation execute-change-set \
  --stack-name dev-app --change-set-name naikkan-instance

# 3b. Atau buang bila tidak setuju
aws cloudformation delete-change-set \
  --stack-name dev-app --change-set-name naikkan-instance
```

Yang wajib dibaca dari change set:

- **Remove**: resource akan dihapus. Pastikan memang disengaja.
- **Replacement: True**: resource diganti baru. Untuk resource berdata
  (database, bucket, volume) ini titik paling berbahaya; pastikan
  `UpdateReplacePolicy` dan backup sudah benar.
- **Replacement: Conditional**: bisa jadi penggantian tergantung keadaan;
  perlakukan seperti True sampai terbukti sebaliknya.
- Perubahan yang tidak kamu harapkan adalah tanda template dan keadaan stack
  sudah berbeda (drift) atau parameter ikut berubah tanpa sadar. Berhenti dan
  selidiki, jangan eksekusi.

Change set juga dipakai untuk membuat stack baru secara bertahap
(`--change-set-type CREATE`) dan untuk import resource (`IMPORT`).

## 14. Drift detection

Drift adalah perbedaan antara konfigurasi nyata resource dan template,
biasanya karena seseorang mengubah resource manual lewat console/CLI di luar
CloudFormation. Drift membuat update berikutnya tidak terduga: CloudFormation
menghitung perubahan dari template lama, bukan dari keadaan nyata.

```bash
# Mulai deteksi untuk satu stack
aws cloudformation detect-stack-drift --stack-name dev-app

# Lihat hasil per resource yang menyimpang
aws cloudformation describe-stack-resource-drifts \
  --stack-name dev-app \
  --stack-resource-drift-status-filters MODIFIED DELETED
```

Hasil per resource: `IN_SYNC`, `MODIFIED` (properti berbeda, ditampilkan
nilai harapan vs nilai nyata), `DELETED` (resource hilang), `NOT_CHECKED`
(resource type tidak mendukung deteksi drift).

Cara menindaklanjuti drift, pilih satu dengan sadar:

1. **Kembalikan ke template**: update stack dengan template yang sama; 
   CloudFormation menimpa perubahan manual pada properti yang dikelola.
2. **Adopsi ke template**: ubah template agar sesuai keadaan nyata, lalu
   update. Ini benar bila perubahan manual memang keputusan baru.
3. Jangan biarkan drift menumpuk; drift yang dibiarkan membuat change set
   berikutnya sulit dipercaya.

Tidak semua resource type dan properti mendukung drift detection. Daftar
dukungannya ada di dokumen resmi; `NOT_CHECKED` bukan berarti aman, hanya
berarti tidak diperiksa.

## 15. Rollback dan kegagalan

Rollback adalah usaha CloudFormation mengembalikan stack ke keadaan sebelum
operasi yang gagal:

- **Create gagal** → resource yang sempat dibuat dihapus (`ROLLBACK_COMPLETE`).
  Stack gagal itu harus dihapus dulu sebelum nama sama dipakai lagi.
- **Update gagal** → dikembalikan ke konfigurasi sebelum update
  (`UPDATE_ROLLBACK_COMPLETE`). Stack tetap melayani dengan konfigurasi lama.
- **Rollback update gagal** (`UPDATE_ROLLBACK_FAILED`) → stack macet. Penyebab
  umum: resource yang mau dikembalikan sudah diubah/dihapus manual, atau
  kuota/izin berubah. Jalan keluarnya:

```bash
# Lanjutkan rollback, lewati resource yang tidak bisa dikembalikan
aws cloudformation continue-update-rollback \
  --stack-name dev-app \
  --resources-to-skip NamaLogicalResource
```

  Resource yang dilewati akan berbeda dari template; sesudah stack pulih,
  selaraskan lewat update berikutnya dan cek drift.

Hal yang rollback TIDAK bisa jamin:

- Data yang sudah terhapus saat replacement tidak kembali oleh rollback.
  Perlindungan data adalah backup + `DeletionPolicy`/`UpdateReplacePolicy`,
  bukan rollback.
- Perubahan di luar CloudFormation (mis. isi bucket, baris database) tidak
  dilacak dan tidak di-rollback.
- Resource dengan `DeletionPolicy: Retain` sengaja tidak dihapus rollback.

Membaca kegagalan: event stack urut waktu; cari kegagalan **pertama**
(`CREATE_FAILED`/`UPDATE_FAILED` paling awal) beserta `ResourceStatusReason`-nya.
Kegagalan berikutnya biasanya hanya akibat ("Resource creation cancelled").

```bash
aws cloudformation describe-stack-events --stack-name dev-app \
  --query "StackEvents[?contains(ResourceStatus,'FAILED')].{Waktu:Timestamp,Resource:LogicalResourceId,Status:ResourceStatus,Alasan:ResourceStatusReason}" \
  --output table
```

## 16. Nested stack

Nested stack memecah template besar menjadi template anak yang dipanggil
template induk sebagai resource `AWS::CloudFormation::Stack`. Cocok untuk
bagian yang dipakai ulang (jaringan, database, aplikasi) dan untuk melewati
batas ukuran/jumlah resource satu template.

```yaml
Resources:
  NetworkStack:
    Type: AWS::CloudFormation::Stack
    Properties:
      TemplateURL: https://s3.amazonaws.com/bucket-template/network.yaml
      Parameters:
        Environment: !Ref Environment
      Tags:
        - Key: Environment
          Value: !Ref Environment

  AppStack:
    Type: AWS::CloudFormation::Stack
    Properties:
      TemplateURL: https://s3.amazonaws.com/bucket-template/app.yaml
      Parameters:
        Environment: !Ref Environment
        VpcId: !GetAtt NetworkStack.Outputs.VpcId
```

Aturan nested stack:

- Template anak harus bisa diakses lewat URL S3. Untuk template lokal,
  `aws cloudformation package` mengunggah template anak (dan artefak lain)
  ke S3 dan menulis ulang referensinya, lalu hasilnya di-deploy:

```bash
aws cloudformation package \
  --template-file parent.yaml \
  --s3-bucket bucket-template \
  --output-template-file packaged.yaml

aws cloudformation deploy \
  --template-file packaged.yaml \
  --stack-name prod-app \
  --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND
```

- Output anak dibaca induk lewat `!GetAtt AnakStack.Outputs.NamaOutput`.
- Update induk bisa meng-update anak; menghapus induk menghapus anaknya
  (kecuali yang di-Retain).
- Nested stack terikat erat dengan induknya. Bila bagian-bagian harus hidup
  dan di-update terpisah oleh tim berbeda, pakai stack terpisah +
  cross-stack reference (bagian 17), bukan nested.

## 17. Cross-stack reference

Stack terpisah berbagi nilai lewat Export/ImportValue: stack jaringan
mengekspor `dev-VpcId`, stack aplikasi mengimpornya.

```yaml
# Stack jaringan (Outputs)
Outputs:
  VpcId:
    Value: !Ref Vpc
    Export:
      Name: !Sub '${Environment}-VpcId'

# Stack aplikasi (di mana pun nilai dibutuhkan)
Resources:
  Instance:
    Type: AWS::EC2::Instance
    Properties:
      SubnetId: !Select [0, !Split [',', !ImportValue dev-PublicSubnetIds]]
```

Konsekuensi yang harus dipahami sebelum memakai export:

- Selama export diimpor stack lain, stack pemilik **tidak bisa dihapus** dan
  nilai export **tidak bisa diubah**. Urutan bongkar harus dari pengimpor dulu.
- Nama export unik per akun+Region; beri awalan lingkungan/stack.
- Untuk ketergantungan yang longgar, alternatifnya: lewatkan nilai sebagai
  Parameter (diisi pipeline), simpan di SSM Parameter Store, atau baca output
  stack lain dengan `Fn::GetStackOutput`. Pilihan ini tidak mengunci stack
  pemilik seperti export.

## 18. Custom resource dan macro

Dua jalan keluar saat resource/logika yang dibutuhkan tidak ada di
CloudFormation bawaan:

### Custom resource

Resource buatan sendiri: template mendeklarasikan resource bertipe
`Custom::NamaApaSaja` (atau `AWS::CloudFormation::CustomResource`) dengan
`ServiceToken` menunjuk Lambda (atau SNS) yang menerima event
Create/Update/Delete dan wajib membalas sukses/gagal ke URL yang diberikan
CloudFormation.

```yaml
Resources:
  PembersihData:
    Type: Custom::PembersihData
    Properties:
      ServiceToken: !GetAtt FungsiCustom.Arn
      BucketName: !Ref Bucket
```

Aturan keras custom resource: handler yang tidak membalas membuat stack
menunggu sampai timeout (bisa berjam-jam). Handler wajib membalas di semua
jalur, termasuk saat error, dan wajib idempoten karena event bisa terkirim
ulang. Pakai library pembantu resmi (`cfn-response` untuk ZipFile inline,
atau modul `crhelper`) daripada menulis protokol balasnya sendiri.

### Macro dan transform

Macro adalah Lambda yang mengubah template sebelum diproses
(`Transform:` di tingkat template, atau `Fn::Transform` pada potongan).
Contoh bawaan terpenting:

- **AWS SAM** (`AWS::Serverless-2016-10-31`): menulis `AWS::Serverless::Function`,
  `AWS::Serverless::Api`, dll. yang diperluas menjadi resource Lambda/API
  Gateway/IAM biasa. Resource `AWS::Serverless::*` ada di inventaris bagian 26.
- **AWS::LanguageExtensions**: mengaktifkan `Fn::ForEach`, `Fn::Length`,
  `Fn::ToJsonString`, dan parameter di tempat yang biasanya tidak boleh.
- **AWS::Include**: menyisipkan potongan template dari S3.

Template ber-macro butuh `--capabilities CAPABILITY_AUTO_EXPAND` saat deploy,
dan change set menampilkan hasil perluasannya.

Registry CloudFormation juga memungkinkan resource type dan module pihak
ketiga terdaftar (CloudFormation Registry / public extensions). Perlakukan
seperti kode pihak ketiga: periksa penerbit, izin yang diminta, dan versi
sebelum mengaktifkannya di akun.

## 19. IAM, capability, dan keamanan

### Siapa yang membuat resource

Secara default CloudFormation memakai kredensial pemanggil untuk membuat
resource. Pola yang benar untuk tim dan CI/CD:

1. Buat IAM role khusus CloudFormation dengan izin hanya untuk resource yang
   memang dikelola stack itu (service role).
2. Pipeline hanya diberi izin `cloudformation:*` terbatas + `iam:PassRole`
   ke role itu, bukan izin membuat resource langsung.
3. Deploy dengan `--role-arn arn:...:role/cloudformation-deployer`.

Dengan begitu, manusia/pipeline tidak bisa membuat resource liar di luar
template, dan semua perubahan tercatat lewat stack.

### Capability

| Capability | Artinya |
|---|---|
| `CAPABILITY_IAM` | Template membuat resource IAM (role/policy) dengan nama dari AWS. |
| `CAPABILITY_NAMED_IAM` | Template menentukan nama resource IAM sendiri. Nama tetap berisiko bentrok dan menyulitkan replacement; hindari kecuali perlu. |
| `CAPABILITY_AUTO_EXPAND` | Template memakai macro/transform yang memperluas template. |

Capability adalah pengakuan sadar, bukan formalitas: template yang membuat
IAM role berizin luas adalah template yang bisa mengambil alih akun. Review
policy di template seperti review kode keamanan.

### Stack policy

Stack policy membatasi update yang boleh dilakukan pada stack yang sudah ada,
mis. melarang penggantian/penghapusan database:

```json
{
  "Statement": [
    { "Effect": "Allow", "Action": "Update:*", "Principal": "*", "Resource": "*" },
    { "Effect": "Deny", "Action": ["Update:Replace", "Update:Delete"],
      "Principal": "*", "Resource": "LogicalResourceId/Database" }
  ]
}
```

```bash
aws cloudformation set-stack-policy --stack-name prod-app \
  --stack-policy-body file://stack-policy.json
```

Stack policy hanya mengatur update lewat CloudFormation; ia tidak menghentikan
penghapusan manual resource di console. Untuk itu pakai IAM dan SCP.

### Prinsip keamanan template

- Least privilege pada setiap role/policy di template; jangan `Action: "*"`
  atau `Resource: "*"` tanpa alasan tertulis.
- Jangan hardcode secret, account ID, ARN, atau Region; pakai pseudo
  parameter dan dynamic reference.
- Security group: buka port seminimal mungkin, dari CIDR/sumber sesempit
  mungkin. `0.0.0.0/0` untuk SSH/RDP/database adalah temuan keamanan.
- Bucket dan database privat secara default: blokir akses publik S3,
  `PubliclyAccessible: false` untuk RDS, enkripsi saat diam (at rest) aktif.
- Aktifkan termination protection untuk stack produksi, dan
  `DeletionPolicy: Retain`/`Snapshot` untuk resource berdata.
- Template adalah kode: simpan di Git, review pull request, lint di CI
  (bagian 20), dan jangan deploy template dari sumber tak dikenal tanpa
  membaca seluruh isinya, terutama bagian IAM dan custom resource.

## 20. Best practices

Mengikuti halaman resmi CloudFormation best practices, diterjemahkan jadi
kebiasaan kerja:

1. **Satu template, satu maksud.** Pisahkan jaringan, data, dan aplikasi
   menjadi stack/nested stack sendiri-sendiri agar update dan rollback
   berlingkup kecil.
2. **Parameterize yang berubah antar-lingkungan**, mapping untuk yang tetap,
   pseudo parameter untuk akun/Region/partisi. Template yang sama harus bisa
   deploy ke dev dan prod hanya dengan parameter berbeda.
3. **Jangan hardcode nama fisik** (nama bucket, nama role, nama tabel) kecuali
   memang harus. Nama dari AWS menghindari bentrok dan memudahkan replacement.
   Bila harus menamai, sertakan nama stack/lingkungan + account ID.
4. **Lindungi resource berdata**: `DeletionPolicy: Retain` atau `Snapshot`,
   `UpdateReplacePolicy` yang sama, backup aktif, termination protection.
5. **Selalu change set sebelum update** yang menyentuh produksi; baca
   Replacement dan Remove.
6. **Lint dan validasi di CI** sebelum deploy:

```bash
pip install cfn-lint
cfn-lint template.yaml
aws cloudformation validate-template --template-body file://template.yaml
```

   `validate-template` hanya memeriksa sintaks dasar; `cfn-lint` memeriksa
   skema resource, nilai enum, dan banyak kesalahan umum. Keduanya bukan
   pengganti change set.
7. **Tag semua stack** (lingkungan, proyek, pemilik) untuk biaya dan
   inventaris; tag stack menurun ke resource.
8. **Jangan ubah resource stack secara manual.** Perubahan manual = drift.
   Semua perubahan lewat template.
9. **Versioning template di Git** dan deploy dari commit yang jelas, bukan
   dari file lokal yang tidak tercatat.
10. **Uji di lingkungan bukan-produksi** dengan parameter semirip produksi;
    kegagalan pertama jangan terjadi di prod.
11. **Dokumentasikan parameter** dengan `Description` dan batas
    (`AllowedValues`, pattern) supaya pengisi tidak menebak.
12. **Rencanakan cleanup sejak membuat**: tahu resource mana yang Retain,
    bucket mana yang harus dikosongkan, dan urutan bongkar antar-stack.

## 21. Hemat biaya

CloudFormation sendiri gratis; yang ditagih adalah resource yang dibuatnya.
Kebocoran biaya latihan paling umum:

| Sumber biaya | Cara hemat |
|---|---|
| NAT Gateway (per jam + per GB) | Jangan buat untuk latihan; subnet privat tanpa NAT, atau pakai VPC Endpoint untuk layanan AWS tertentu. Lihat `examples/vpc.yaml`. |
| EC2/RDS menyala terus | Instance burstable terkecil (t3/t4g micro), Single-AZ untuk RDS latihan, hapus stack selesai latihan. RDS tetap ditagih walau idle. |
| Elastic IP tidak terpakai | EIP yang tidak terpasang ke instance yang menyala ditagih. Lepaskan saat cleanup. |
| Volume EBS & snapshot sisa | `DeleteOnTermination: true` untuk volume latihan; hapus snapshot lama. |
| Log CloudWatch menumpuk | Pasang `RetentionInDays` pendek pada log group Lambda/aplikasi. |
| Bucket S3 versi lama | Lifecycle: pindah ke STANDARD_IA/GLACIER lalu kedaluwarsa; batalkan multipart gagal. Lihat `examples/s3.yaml`. |
| Load balancer idle | ALB/NLB ditagih per jam; untuk latihan kecil pertimbangkan API Gateway/Lambda. |
| Lambda memori besar | arm64 + memori secukupnya; ukur durasi sebelum menaikkan memori. |
| API Gateway REST | HTTP API lebih murah per request untuk API JSON sederhana. Lihat `examples/api-gateway.yaml`. |

Kebiasaan: beri tag lingkungan, pasang AWS Budgets dengan alarm email, dan
jadwalkan penghapusan stack latihan. Stack yang lupa dihapus adalah tagihan
yang tidak perlu.

## 22. Troubleshooting

| Gejala | Penyebab umum | Tindakan |
|---|---|---|
| `Template format error` / YAML tidak terbaca | Indentasi tab, `2010-09-09` tanpa kutip, string khusus tidak dikutip | Perbaiki YAML; jalankan `cfn-lint`. |
| `Resource type ... does not exist` | Salah ketik `Type`, atau resource tidak tersedia di Region itu | Cek ejaan di inventaris bagian 26 dan ketersediaan Region. |
| `Requires capabilities: [CAPABILITY_IAM]` | Template membuat IAM tanpa pengakuan | Tambah `--capabilities CAPABILITY_IAM` (atau `CAPABILITY_NAMED_IAM` bila nama ditentukan sendiri). |
| `... already exists` | Nama fisik bentrok (bucket global, nama role, export) | Jangan hardcode nama; sertakan stack/lingkungan/account ID. |
| Stack macet lama di satu resource | Menunggu sinyal `cfn-signal`, custom resource tidak membalas, atau resource memang lambat (RDS, CloudFront) | Baca event; periksa handler custom resource; bersabar untuk resource yang memang lama. |
| `CREATE_FAILED` lalu rollback | Izin kurang, kuota habis, nilai properti ditolak layanan | Baca `ResourceStatusReason` kegagalan pertama (bagian 15). |
| Update tidak mengubah apa pun | Template dan parameter identik dengan keadaan stack | Pastikan file yang di-deploy benar-benar versi baru; cek parameter `UsePreviousValue`. |
| Change set menunjukkan perubahan tak terduga | Drift, atau parameter berubah tanpa sadar | Berhenti; cek drift (bagian 14) sebelum eksekusi. |
| `Export ... cannot be updated/deleted as it is in use` | Stack lain masih mengimpor export itu | Update/hapus stack pengimpor dulu (bagian 17). |
| `DELETE_FAILED`: bucket tidak kosong | S3 menolak menghapus bucket berisi | Kosongkan bucket (termasuk versi lama) lalu ulangi delete, atau `--retain-resources`. |
| `UPDATE_ROLLBACK_FAILED` | Resource tidak bisa dikembalikan (diubah manual, izin berubah) | `continue-update-rollback --resources-to-skip ...`, lalu selaraskan (bagian 15). |
| Circular dependency | Dua resource saling merujuk | Putus siklus: pisahkan resource ketiga (mis. security group rule terpisah) atau longgarkan referensi jadi parameter. |
| Nested stack gagal memuat template | URL S3 salah / tidak ada izin baca | Pakai `aws cloudformation package`; periksa bucket policy template. |
| Nilai parameter ditolak | Melanggar `AllowedValues`/pattern/batas, atau resource ID tidak ada di Region | Baca pesan constraint; pastikan ID berasal dari Region yang sama. |
| Drift `NOT_CHECKED` | Resource type tidak mendukung drift detection | Bukan jaminan bersih; periksa manual bila kritis. |

Perintah diagnosis yang paling berguna:

```bash
aws cloudformation describe-stacks --stack-name dev-app
aws cloudformation describe-stack-events --stack-name dev-app --max-items 20
aws cloudformation list-stack-resources --stack-name dev-app
aws cloudformation get-template --stack-name dev-app --template-stage Processed
```

## 23. Cleanup: menghapus stack dengan aman

Urutan bongkar yang aman:

1. Pastikan tidak ada stack lain yang mengimpor export stack ini.
2. Matikan termination protection bila aktif:
   `aws cloudformation update-termination-protection --stack-name X --no-enable-termination-protection`
3. Kosongkan bucket S3 yang akan dihapus (termasuk semua versi dan delete
   marker), atau terima bahwa bucket `Retain` akan tertinggal dan harus
   dihapus manual.
4. Hapus stack dan tunggu selesai:

```bash
aws cloudformation delete-stack --stack-name dev-app
aws cloudformation wait stack-delete-complete --stack-name dev-app
```

5. Periksa sisa: resource `Retain`, snapshot dari `DeletionPolicy: Snapshot`,
   log group, dan Elastic IP. Sisa-sisa ini tetap ditagih atau menyimpan data.
6. Bila `DELETE_FAILED`, baca event-nya, perbaiki penyebab (biasanya bucket
   tidak kosong atau resource dipakai di luar stack), lalu ulangi. Pilihan
   terakhir: `delete-stack --retain-resources LogicalId` untuk melepaskan
   resource bandel dari stack dan mengurusnya manual.

## 24. Contoh template hemat di repo ini

> **Status uji jujur:** semua 6 contoh di folder [`examples/`](examples/) sudah
> divalidasi sintaks YAML-nya (termasuk tag `!Ref`/`!Sub`/dst.) dan lolos
> `cfn-lint` tanpa temuan saat ditulis, **tetapi belum dideploy ke akun AWS
> sungguhan**. Selalu periksa parameter, jalankan change set, cek ketersediaan
> serta tarif di Region tujuan, dan siapkan cleanup sebelum deploy.

Checklist singkat sebelum mencoba deploy salah satu contoh:

1. Pastikan Region tujuan (`--region ap-southeast-3` atau Region lain) mendukung resource terkait.
2. Periksa parameter tanpa `Default` (mis. `AllowedSshCidr`, `KeyPairName`, `VpcId`) dan isi sesuai akunmu.
3. Jalankan `aws cloudformation create-change-set` lebih dulu sebelum eksekusi pada akun yang sudah dipakai bekerja.
4. Catat resource berbayar per jam (EC2, RDS) dan hapus stack segera setelah latihan selesai.

| File | Isi | Catatan hemat/aman |
|---|---|---|
| [`examples/vpc.yaml`](examples/vpc.yaml) | VPC, IGW, 2 subnet publik + 2 privat, route table, export ID | Tanpa NAT Gateway; subnet dihitung `!Cidr` + `!GetAZs` |
| [`examples/ec2.yaml`](examples/ec2.yaml) | 1 EC2 + security group | AMI AL2023 terbaru via parameter SSM, gp3 8 GB terenkripsi, IMDSv2 wajib, SSH hanya /32 pemilik |
| [`examples/s3.yaml`](examples/s3.yaml) | Bucket privat + bucket policy | Blokir publik, enkripsi, versioning, lifecycle hemat, tolak non-TLS, `DeletionPolicy: Retain` |
| [`examples/lambda.yaml`](examples/lambda.yaml) | Lambda Python + role + log group | arm64, memori 128 MB, retensi log 7 hari |
| [`examples/api-gateway.yaml`](examples/api-gateway.yaml) | HTTP API + Lambda | HTTP API (lebih murah dari REST API), throttling stage, rute `GET /halo/{nama}` |
| [`examples/rds.yaml`](examples/rds.yaml) | RDS MySQL + subnet group + SG | db.t4g.micro Single-AZ, privat, password dikelola Secrets Manager, hanya dari SG aplikasi |

Contoh urutan deploy jaringan → aplikasi:

```bash
aws cloudformation deploy --stack-name dev-vpc \
  --template-file examples/vpc.yaml \
  --parameter-overrides Environment=dev --region ap-southeast-3

aws cloudformation deploy --stack-name dev-api \
  --template-file examples/api-gateway.yaml \
  --parameter-overrides Environment=dev \
  --capabilities CAPABILITY_IAM --region ap-southeast-3
```

## 25. Perintah AWS CLI yang paling sering dipakai

```bash
# Validasi & lint
aws cloudformation validate-template --template-body file://template.yaml
cfn-lint template.yaml

# Buat / update (deploy memilih sendiri) dan tunggu
aws cloudformation deploy --stack-name dev-app --template-file template.yaml \
  --parameter-overrides Environment=dev --capabilities CAPABILITY_IAM

# Status, output, resource, event
aws cloudformation describe-stacks --stack-name dev-app \
  --query 'Stacks[0].{Status:StackStatus,Outputs:Outputs}'
aws cloudformation list-stack-resources --stack-name dev-app
aws cloudformation describe-stack-events --stack-name dev-app --max-items 20

# Change set: buat, baca, eksekusi / buang (bagian 13)
aws cloudformation create-change-set --stack-name dev-app \
  --change-set-name ubah-1 --template-body file://template.yaml
aws cloudformation describe-change-set --stack-name dev-app --change-set-name ubah-1
aws cloudformation execute-change-set --stack-name dev-app --change-set-name ubah-1

# Drift (bagian 14)
aws cloudformation detect-stack-drift --stack-name dev-app
aws cloudformation describe-stack-resource-drifts --stack-name dev-app \
  --stack-resource-drift-status-filters MODIFIED DELETED

# Package template lokal berisi nested stack / artefak (bagian 16)
aws cloudformation package --template-file parent.yaml \
  --s3-bucket bucket-template --output-template-file packaged.yaml

# Hapus dan tunggu (bagian 23)
aws cloudformation delete-stack --stack-name dev-app
aws cloudformation wait stack-delete-complete --stack-name dev-app
```

## 26. Inventaris lengkap resource type resmi per service


Bagian ini adalah inventaris **lengkap, tanpa menghilangkan service apa pun**,
dari seluruh resource type CloudFormation resmi yang terdaftar di skema
resource provider AWS. Cara menyusunnya, supaya bisa diverifikasi ulang:

- Sumber daftar: skema resource provider resmi AWS sebagaimana didistribusikan
  alat resmi AWS `cfn-lint` 1.64.0 (data `schemas/providers/<region>.json`),
  diambil **gabungan (union) semua Region**, bukan satu Region saja, supaya
  resource yang hanya ada di Region tertentu tidak hilang.
- Tanggal pengambilan: 31 Desember 2026.
- Hasil hitungan: **323 namespace service** dan **2002 resource type**.
  Sebagai pembanding per Region: `us-east-1` punya 1957 resource type
  dari 315 namespace; `ap-southeast-3` (Jakarta) punya
  1106 resource type dari 162 namespace.
  Artinya: tidak semua resource tersedia di semua Region; selalu cek Region tujuan.
- Indeks resmi Template Reference mengelompokkan resource ke dalam 274 halaman
  service (mis. beberapa namespace digabung dalam satu halaman service, dan
  namespace lama yang sudah tidak dipromosikan bisa tidak muncul di indeks).
  Indeks itu otoritas tampilannya:
  <https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-template-resource-type-ref.html>
- Tautan per service mengikuti pola resmi halaman service, contoh yang
  terverifikasi: `AWS_EC2.html`, `AWS_S3.html`, `AWS_Lambda.html`,
  `AWS_ApiGateway.html`. Tautan per resource mengikuti pola resmi
  `aws-resource-<service>-<resource>.html` huruf kecil, contoh terverifikasi:
  `aws-resource-ec2-instance.html`, `aws-resource-medialive-channel.html`,
  `aws-resource-glue-database.html`. Untuk namespace lama/deprecated yang
  halamannya sudah ditarik AWS, tautan bisa 404; dalam hal itu indeks resmi di
  atas dan skema registry adalah rujukan terakhirnya.
- Jumlah resource per service di bawah dihitung dari daftar yang sama, dan
  totalnya sama dengan jumlah seluruh resource type di atas. Bila AWS menambah
  resource baru, angka ini berubah; regenerasi inventaris dari skema terbaru
  adalah cara memperbaruinya, bukan mengedit manual.

### Ringkasan jumlah resource per service

| Service (namespace) | Jumlah resource type | Tautan resmi |
|---|---:|---|

| `Alexa::ASK` | 1 | [Template Reference Alexa::ASK](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/Alexa_ASK.html) |
| `AMZN::SDC` | 1 | [Template Reference AMZN::SDC](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AMZN_SDC.html) |
| `AWS::AccessAnalyzer` | 2 | [Template Reference AWS::AccessAnalyzer](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AccessAnalyzer.html) |
| `AWS::AccountAccess` | 2 | [Template Reference AWS::AccountAccess](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AccountAccess.html) |
| `AWS::ACMPCA` | 4 | [Template Reference AWS::ACMPCA](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ACMPCA.html) |
| `AWS::AgentRegistry` | 3 | [Template Reference AWS::AgentRegistry](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AgentRegistry.html) |
| `AWS::AIOps` | 1 | [Template Reference AWS::AIOps](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AIOps.html) |
| `AWS::AmazonMQ` | 3 | [Template Reference AWS::AmazonMQ](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AmazonMQ.html) |
| `AWS::Amplify` | 4 | [Template Reference AWS::Amplify](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Amplify.html) |
| `AWS::AmplifyGen3` | 6 | [Template Reference AWS::AmplifyGen3](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AmplifyGen3.html) |
| `AWS::AmplifyUIBuilder` | 3 | [Template Reference AWS::AmplifyUIBuilder](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AmplifyUIBuilder.html) |
| `AWS::ApiGateway` | 22 | [Template Reference AWS::ApiGateway](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ApiGateway.html) |
| `AWS::ApiGatewayV2` | 15 | [Template Reference AWS::ApiGatewayV2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ApiGatewayV2.html) |
| `AWS::APIPortal` | 12 | [Template Reference AWS::APIPortal](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_APIPortal.html) |
| `AWS::AppConfig` | 10 | [Template Reference AWS::AppConfig](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppConfig.html) |
| `AWS::AppFabric` | 4 | [Template Reference AWS::AppFabric](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppFabric.html) |
| `AWS::AppFlow` | 3 | [Template Reference AWS::AppFlow](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppFlow.html) |
| `AWS::AppIntegrations` | 3 | [Template Reference AWS::AppIntegrations](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppIntegrations.html) |
| `AWS::ApplicationAutoScaling` | 2 | [Template Reference AWS::ApplicationAutoScaling](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ApplicationAutoScaling.html) |
| `AWS::ApplicationInsights` | 1 | [Template Reference AWS::ApplicationInsights](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ApplicationInsights.html) |
| `AWS::ApplicationSignals` | 4 | [Template Reference AWS::ApplicationSignals](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ApplicationSignals.html) |
| `AWS::AppMesh` | 7 | [Template Reference AWS::AppMesh](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppMesh.html) |
| `AWS::AppRunner` | 5 | [Template Reference AWS::AppRunner](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppRunner.html) |
| `AWS::AppStream` | 13 | [Template Reference AWS::AppStream](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppStream.html) |
| `AWS::AppSync` | 13 | [Template Reference AWS::AppSync](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppSync.html) |
| `AWS::AppTest` | 1 | [Template Reference AWS::AppTest](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppTest.html) |
| `AWS::APS` | 5 | [Template Reference AWS::APS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_APS.html) |
| `AWS::ARCRegionSwitch` | 1 | [Template Reference AWS::ARCRegionSwitch](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ARCRegionSwitch.html) |
| `AWS::ARCZonalShift` | 2 | [Template Reference AWS::ARCZonalShift](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ARCZonalShift.html) |
| `AWS::Assurance` | 1 | [Template Reference AWS::Assurance](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Assurance.html) |
| `AWS::Athena` | 6 | [Template Reference AWS::Athena](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Athena.html) |
| `AWS::AuditManager` | 3 | [Template Reference AWS::AuditManager](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AuditManager.html) |
| `AWS::AutoScaling` | 6 | [Template Reference AWS::AutoScaling](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AutoScaling.html) |
| `AWS::AutoScalingPlans` | 1 | [Template Reference AWS::AutoScalingPlans](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AutoScalingPlans.html) |
| `AWS::AWSExternalAnthropic` | 1 | [Template Reference AWS::AWSExternalAnthropic](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AWSExternalAnthropic.html) |
| `AWS::B2BI` | 4 | [Template Reference AWS::B2BI](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_B2BI.html) |
| `AWS::Backup` | 11 | [Template Reference AWS::Backup](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Backup.html) |
| `AWS::BackupExternal` | 4 | [Template Reference AWS::BackupExternal](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BackupExternal.html) |
| `AWS::BackupGateway` | 1 | [Template Reference AWS::BackupGateway](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BackupGateway.html) |
| `AWS::Batch` | 7 | [Template Reference AWS::Batch](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Batch.html) |
| `AWS::BCM` | 2 | [Template Reference AWS::BCM](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BCM.html) |
| `AWS::BCMDataExports` | 1 | [Template Reference AWS::BCMDataExports](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BCMDataExports.html) |
| `AWS::BcmPricingCalculator` | 3 | [Template Reference AWS::BcmPricingCalculator](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BcmPricingCalculator.html) |
| `AWS::Bedrock` | 23 | [Template Reference AWS::Bedrock](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Bedrock.html) |
| `AWS::BedrockAgentCore` | 27 | [Template Reference AWS::BedrockAgentCore](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BedrockAgentCore.html) |
| `AWS::BedrockMantle` | 1 | [Template Reference AWS::BedrockMantle](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BedrockMantle.html) |
| `AWS::Billing` | 1 | [Template Reference AWS::Billing](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Billing.html) |
| `AWS::BillingConductor` | 4 | [Template Reference AWS::BillingConductor](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BillingConductor.html) |
| `AWS::Braket` | 1 | [Template Reference AWS::Braket](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Braket.html) |
| `AWS::Budgets` | 2 | [Template Reference AWS::Budgets](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Budgets.html) |
| `AWS::Cases` | 7 | [Template Reference AWS::Cases](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Cases.html) |
| `AWS::Cassandra` | 3 | [Template Reference AWS::Cassandra](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Cassandra.html) |
| `AWS::CDK` | 1 | [Template Reference AWS::CDK](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CDK.html) |
| `AWS::CE` | 3 | [Template Reference AWS::CE](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CE.html) |
| `AWS::CertificateManager` | 5 | [Template Reference AWS::CertificateManager](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CertificateManager.html) |
| `AWS::Chatbot` | 3 | [Template Reference AWS::Chatbot](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Chatbot.html) |
| `AWS::Chime` | 9 | [Template Reference AWS::Chime](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Chime.html) |
| `AWS::CleanRooms` | 9 | [Template Reference AWS::CleanRooms](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CleanRooms.html) |
| `AWS::CleanRoomsML` | 3 | [Template Reference AWS::CleanRoomsML](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CleanRoomsML.html) |
| `AWS::Cloud9` | 1 | [Template Reference AWS::Cloud9](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Cloud9.html) |
| `AWS::CloudExtensions` | 2 | [Template Reference AWS::CloudExtensions](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudExtensions.html) |
| `AWS::CloudFormation` | 21 | [Template Reference AWS::CloudFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudFormation.html) |
| `AWS::CloudFront` | 22 | [Template Reference AWS::CloudFront](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudFront.html) |
| `AWS::CloudHSM` | 1 | [Template Reference AWS::CloudHSM](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudHSM.html) |
| `AWS::CloudTrail` | 5 | [Template Reference AWS::CloudTrail](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudTrail.html) |
| `AWS::CloudWatch` | 22 | [Template Reference AWS::CloudWatch](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudWatch.html) |
| `AWS::CodeArtifact` | 3 | [Template Reference AWS::CodeArtifact](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeArtifact.html) |
| `AWS::CodeBuild` | 4 | [Template Reference AWS::CodeBuild](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeBuild.html) |
| `AWS::CodeCommit` | 1 | [Template Reference AWS::CodeCommit](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeCommit.html) |
| `AWS::CodeConnections` | 2 | [Template Reference AWS::CodeConnections](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeConnections.html) |
| `AWS::CodeDeploy` | 3 | [Template Reference AWS::CodeDeploy](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeDeploy.html) |
| `AWS::CodeGuruProfiler` | 1 | [Template Reference AWS::CodeGuruProfiler](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeGuruProfiler.html) |
| `AWS::CodeGuruReviewer` | 1 | [Template Reference AWS::CodeGuruReviewer](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeGuruReviewer.html) |
| `AWS::CodePipeline` | 3 | [Template Reference AWS::CodePipeline](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodePipeline.html) |
| `AWS::CodeStar` | 1 | [Template Reference AWS::CodeStar](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeStar.html) |
| `AWS::CodeStarConnections` | 3 | [Template Reference AWS::CodeStarConnections](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeStarConnections.html) |
| `AWS::CodeStarNotifications` | 1 | [Template Reference AWS::CodeStarNotifications](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeStarNotifications.html) |
| `AWS::Cognito` | 21 | [Template Reference AWS::Cognito](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Cognito.html) |
| `AWS::Comprehend` | 5 | [Template Reference AWS::Comprehend](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Comprehend.html) |
| `AWS::ComputeOptimizer` | 1 | [Template Reference AWS::ComputeOptimizer](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ComputeOptimizer.html) |
| `AWS::Config` | 11 | [Template Reference AWS::Config](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Config.html) |
| `AWS::Connect` | 39 | [Template Reference AWS::Connect](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Connect.html) |
| `AWS::ConnectCampaigns` | 1 | [Template Reference AWS::ConnectCampaigns](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ConnectCampaigns.html) |
| `AWS::ConnectCampaignsV2` | 3 | [Template Reference AWS::ConnectCampaignsV2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ConnectCampaignsV2.html) |
| `AWS::ControlTower` | 3 | [Template Reference AWS::ControlTower](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ControlTower.html) |
| `AWS::CredentialBroker` | 2 | [Template Reference AWS::CredentialBroker](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CredentialBroker.html) |
| `AWS::CUR` | 1 | [Template Reference AWS::CUR](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CUR.html) |
| `AWS::CustomerProfiles` | 12 | [Template Reference AWS::CustomerProfiles](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CustomerProfiles.html) |
| `AWS::DataBrew` | 6 | [Template Reference AWS::DataBrew](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DataBrew.html) |
| `AWS::DataExchange` | 2 | [Template Reference AWS::DataExchange](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DataExchange.html) |
| `AWS::DataPipeline` | 1 | [Template Reference AWS::DataPipeline](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DataPipeline.html) |
| `AWS::DataSync` | 13 | [Template Reference AWS::DataSync](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DataSync.html) |
| `AWS::DataZone` | 17 | [Template Reference AWS::DataZone](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DataZone.html) |
| `AWS::DAX` | 3 | [Template Reference AWS::DAX](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DAX.html) |
| `AWS::Deadline` | 13 | [Template Reference AWS::Deadline](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Deadline.html) |
| `AWS::Detective` | 3 | [Template Reference AWS::Detective](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Detective.html) |
| `AWS::DeviceFarm` | 7 | [Template Reference AWS::DeviceFarm](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DeviceFarm.html) |
| `AWS::DevOpsAgent` | 6 | [Template Reference AWS::DevOpsAgent](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DevOpsAgent.html) |
| `AWS::DevOpsGuru` | 3 | [Template Reference AWS::DevOpsGuru](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DevOpsGuru.html) |
| `AWS::DirectConnect` | 8 | [Template Reference AWS::DirectConnect](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DirectConnect.html) |
| `AWS::DirectoryService` | 2 | [Template Reference AWS::DirectoryService](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DirectoryService.html) |
| `AWS::DLM` | 1 | [Template Reference AWS::DLM](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DLM.html) |
| `AWS::DMS` | 11 | [Template Reference AWS::DMS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DMS.html) |
| `AWS::DocDB` | 6 | [Template Reference AWS::DocDB](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DocDB.html) |
| `AWS::DocDBElastic` | 2 | [Template Reference AWS::DocDBElastic](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DocDBElastic.html) |
| `AWS::DRS` | 4 | [Template Reference AWS::DRS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DRS.html) |
| `AWS::DSQL` | 2 | [Template Reference AWS::DSQL](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DSQL.html) |
| `AWS::DynamoDB` | 2 | [Template Reference AWS::DynamoDB](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DynamoDB.html) |
| `AWS::EC2` | 129 | [Template Reference AWS::EC2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EC2.html) |
| `AWS::ECR` | 10 | [Template Reference AWS::ECR](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ECR.html) |
| `AWS::ECS` | 12 | [Template Reference AWS::ECS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ECS.html) |
| `AWS::EFS` | 3 | [Template Reference AWS::EFS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EFS.html) |
| `AWS::EKS` | 9 | [Template Reference AWS::EKS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EKS.html) |
| `AWS::ElastiCache` | 12 | [Template Reference AWS::ElastiCache](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElastiCache.html) |
| `AWS::ElasticBeanstalk` | 4 | [Template Reference AWS::ElasticBeanstalk](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElasticBeanstalk.html) |
| `AWS::ElasticLoadBalancing` | 1 | [Template Reference AWS::ElasticLoadBalancing](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElasticLoadBalancing.html) |
| `AWS::ElasticLoadBalancingProxy` | 2 | [Template Reference AWS::ElasticLoadBalancingProxy](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElasticLoadBalancingProxy.html) |
| `AWS::ElasticLoadBalancingV2` | 7 | [Template Reference AWS::ElasticLoadBalancingV2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElasticLoadBalancingV2.html) |
| `AWS::Elasticsearch` | 1 | [Template Reference AWS::Elasticsearch](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Elasticsearch.html) |
| `AWS::ElementalInference` | 2 | [Template Reference AWS::ElementalInference](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElementalInference.html) |
| `AWS::EMR` | 8 | [Template Reference AWS::EMR](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EMR.html) |
| `AWS::EMRContainers` | 4 | [Template Reference AWS::EMRContainers](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EMRContainers.html) |
| `AWS::EMRServerless` | 1 | [Template Reference AWS::EMRServerless](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EMRServerless.html) |
| `AWS::EntityResolution` | 5 | [Template Reference AWS::EntityResolution](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EntityResolution.html) |
| `AWS::Events` | 7 | [Template Reference AWS::Events](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Events.html) |
| `AWS::EventSchemas` | 4 | [Template Reference AWS::EventSchemas](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EventSchemas.html) |
| `AWS::EventsV2` | 4 | [Template Reference AWS::EventsV2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EventsV2.html) |
| `AWS::Evidently` | 5 | [Template Reference AWS::Evidently](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Evidently.html) |
| `AWS::EVS` | 1 | [Template Reference AWS::EVS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EVS.html) |
| `AWS::FinSpace` | 1 | [Template Reference AWS::FinSpace](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_FinSpace.html) |
| `AWS::FIS` | 2 | [Template Reference AWS::FIS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_FIS.html) |
| `AWS::FMS` | 5 | [Template Reference AWS::FMS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_FMS.html) |
| `AWS::Forecast` | 2 | [Template Reference AWS::Forecast](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Forecast.html) |
| `AWS::FraudDetector` | 7 | [Template Reference AWS::FraudDetector](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_FraudDetector.html) |
| `AWS::FSx` | 13 | [Template Reference AWS::FSx](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_FSx.html) |
| `AWS::GameLift` | 11 | [Template Reference AWS::GameLift](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GameLift.html) |
| `AWS::GameLiftStreams` | 2 | [Template Reference AWS::GameLiftStreams](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GameLiftStreams.html) |
| `AWS::GammaDilithium` | 1 | [Template Reference AWS::GammaDilithium](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GammaDilithium.html) |
| `AWS::GlobalAccelerator` | 4 | [Template Reference AWS::GlobalAccelerator](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GlobalAccelerator.html) |
| `AWS::Glue` | 29 | [Template Reference AWS::Glue](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Glue.html) |
| `AWS::Grafana` | 1 | [Template Reference AWS::Grafana](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Grafana.html) |
| `AWS::Greengrass` | 16 | [Template Reference AWS::Greengrass](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Greengrass.html) |
| `AWS::GreengrassV2` | 2 | [Template Reference AWS::GreengrassV2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GreengrassV2.html) |
| `AWS::GroundStation` | 4 | [Template Reference AWS::GroundStation](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GroundStation.html) |
| `AWS::GuardDuty` | 11 | [Template Reference AWS::GuardDuty](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GuardDuty.html) |
| `AWS::HealthAgent` | 1 | [Template Reference AWS::HealthAgent](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_HealthAgent.html) |
| `AWS::HealthImaging` | 1 | [Template Reference AWS::HealthImaging](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_HealthImaging.html) |
| `AWS::HealthLake` | 2 | [Template Reference AWS::HealthLake](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_HealthLake.html) |
| `AWS::IAM` | 18 | [Template Reference AWS::IAM](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IAM.html) |
| `AWS::IdentityStore` | 3 | [Template Reference AWS::IdentityStore](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IdentityStore.html) |
| `AWS::ImageBuilder` | 9 | [Template Reference AWS::ImageBuilder](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ImageBuilder.html) |
| `AWS::Inspector` | 3 | [Template Reference AWS::Inspector](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Inspector.html) |
| `AWS::InspectorV2` | 5 | [Template Reference AWS::InspectorV2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_InspectorV2.html) |
| `AWS::Interconnect` | 1 | [Template Reference AWS::Interconnect](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Interconnect.html) |
| `AWS::InternetMonitor` | 1 | [Template Reference AWS::InternetMonitor](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_InternetMonitor.html) |
| `AWS::Invoicing` | 2 | [Template Reference AWS::Invoicing](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Invoicing.html) |
| `AWS::IoT` | 33 | [Template Reference AWS::IoT](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoT.html) |
| `AWS::IoTAnalytics` | 4 | [Template Reference AWS::IoTAnalytics](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTAnalytics.html) |
| `AWS::IoTCoreDeviceAdvisor` | 1 | [Template Reference AWS::IoTCoreDeviceAdvisor](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTCoreDeviceAdvisor.html) |
| `AWS::IoTFleetWise` | 7 | [Template Reference AWS::IoTFleetWise](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTFleetWise.html) |
| `AWS::IoTManagedIntegrations` | 6 | [Template Reference AWS::IoTManagedIntegrations](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTManagedIntegrations.html) |
| `AWS::IoTSecureTunneling` | 1 | [Template Reference AWS::IoTSecureTunneling](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTSecureTunneling.html) |
| `AWS::IoTSiteWise` | 13 | [Template Reference AWS::IoTSiteWise](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTSiteWise.html) |
| `AWS::IoTThingsGraph` | 1 | [Template Reference AWS::IoTThingsGraph](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTThingsGraph.html) |
| `AWS::IoTTwinMaker` | 5 | [Template Reference AWS::IoTTwinMaker](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTTwinMaker.html) |
| `AWS::IoTWireless` | 11 | [Template Reference AWS::IoTWireless](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTWireless.html) |
| `AWS::IVS` | 11 | [Template Reference AWS::IVS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IVS.html) |
| `AWS::IVSChat` | 2 | [Template Reference AWS::IVSChat](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IVSChat.html) |
| `AWS::KafkaConnect` | 3 | [Template Reference AWS::KafkaConnect](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KafkaConnect.html) |
| `AWS::Kendra` | 6 | [Template Reference AWS::Kendra](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Kendra.html) |
| `AWS::KendraRanking` | 1 | [Template Reference AWS::KendraRanking](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KendraRanking.html) |
| `AWS::Kinesis` | 5 | [Template Reference AWS::Kinesis](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Kinesis.html) |
| `AWS::KinesisAnalytics` | 3 | [Template Reference AWS::KinesisAnalytics](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KinesisAnalytics.html) |
| `AWS::KinesisAnalyticsV2` | 5 | [Template Reference AWS::KinesisAnalyticsV2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KinesisAnalyticsV2.html) |
| `AWS::KinesisFirehose` | 1 | [Template Reference AWS::KinesisFirehose](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KinesisFirehose.html) |
| `AWS::KinesisVideo` | 2 | [Template Reference AWS::KinesisVideo](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KinesisVideo.html) |
| `AWS::KMS` | 3 | [Template Reference AWS::KMS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KMS.html) |
| `AWS::LakeFormation` | 7 | [Template Reference AWS::LakeFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LakeFormation.html) |
| `AWS::Lambda` | 21 | [Template Reference AWS::Lambda](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Lambda.html) |
| `AWS::LaunchWizard` | 1 | [Template Reference AWS::LaunchWizard](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LaunchWizard.html) |
| `AWS::Lex` | 4 | [Template Reference AWS::Lex](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Lex.html) |
| `AWS::LicenseManager` | 6 | [Template Reference AWS::LicenseManager](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LicenseManager.html) |
| `AWS::LicenseManagerLinuxSubscriptions` | 1 | [Template Reference AWS::LicenseManagerLinuxSubscriptions](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LicenseManagerLinuxSubscriptions.html) |
| `AWS::LicenseManagerUserSubscriptions` | 1 | [Template Reference AWS::LicenseManagerUserSubscriptions](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LicenseManagerUserSubscriptions.html) |
| `AWS::Lightsail` | 17 | [Template Reference AWS::Lightsail](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Lightsail.html) |
| `AWS::Location` | 7 | [Template Reference AWS::Location](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Location.html) |
| `AWS::Logs` | 16 | [Template Reference AWS::Logs](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Logs.html) |
| `AWS::LookoutEquipment` | 1 | [Template Reference AWS::LookoutEquipment](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LookoutEquipment.html) |
| `AWS::M2` | 3 | [Template Reference AWS::M2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_M2.html) |
| `AWS::Macie` | 5 | [Template Reference AWS::Macie](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Macie.html) |
| `AWS::ManagedBlockchain` | 3 | [Template Reference AWS::ManagedBlockchain](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ManagedBlockchain.html) |
| `AWS::MediaConnect` | 15 | [Template Reference AWS::MediaConnect](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaConnect.html) |
| `AWS::MediaConvert` | 4 | [Template Reference AWS::MediaConvert](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaConvert.html) |
| `AWS::MediaLive` | 15 | [Template Reference AWS::MediaLive](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaLive.html) |
| `AWS::MediaPackage` | 5 | [Template Reference AWS::MediaPackage](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaPackage.html) |
| `AWS::MediaPackageV2` | 5 | [Template Reference AWS::MediaPackageV2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaPackageV2.html) |
| `AWS::MediaStore` | 1 | [Template Reference AWS::MediaStore](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaStore.html) |
| `AWS::MediaTailor` | 9 | [Template Reference AWS::MediaTailor](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaTailor.html) |
| `AWS::MemoryDB` | 7 | [Template Reference AWS::MemoryDB](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MemoryDB.html) |
| `AWS::MGN` | 6 | [Template Reference AWS::MGN](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MGN.html) |
| `AWS::MPA` | 2 | [Template Reference AWS::MPA](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MPA.html) |
| `AWS::MSK` | 9 | [Template Reference AWS::MSK](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MSK.html) |
| `AWS::MWAA` | 1 | [Template Reference AWS::MWAA](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MWAA.html) |
| `AWS::MWAAServerless` | 1 | [Template Reference AWS::MWAAServerless](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MWAAServerless.html) |
| `AWS::Neptune` | 7 | [Template Reference AWS::Neptune](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Neptune.html) |
| `AWS::NeptuneGraph` | 3 | [Template Reference AWS::NeptuneGraph](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NeptuneGraph.html) |
| `AWS::NetworkFirewall` | 7 | [Template Reference AWS::NetworkFirewall](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NetworkFirewall.html) |
| `AWS::NetworkFlowMonitor` | 3 | [Template Reference AWS::NetworkFlowMonitor](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NetworkFlowMonitor.html) |
| `AWS::NetworkManager` | 21 | [Template Reference AWS::NetworkManager](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NetworkManager.html) |
| `AWS::NetworkMonitor` | 2 | [Template Reference AWS::NetworkMonitor](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NetworkMonitor.html) |
| `AWS::NetworkSecurityManager` | 5 | [Template Reference AWS::NetworkSecurityManager](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NetworkSecurityManager.html) |
| `AWS::NimbleStudio` | 1 | [Template Reference AWS::NimbleStudio](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NimbleStudio.html) |
| `AWS::Notifications` | 7 | [Template Reference AWS::Notifications](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Notifications.html) |
| `AWS::NotificationsContacts` | 1 | [Template Reference AWS::NotificationsContacts](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NotificationsContacts.html) |
| `AWS::NovaAct` | 1 | [Template Reference AWS::NovaAct](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NovaAct.html) |
| `AWS::Oam` | 2 | [Template Reference AWS::Oam](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Oam.html) |
| `AWS::ObservabilityAdmin` | 8 | [Template Reference AWS::ObservabilityAdmin](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ObservabilityAdmin.html) |
| `AWS::ODB` | 7 | [Template Reference AWS::ODB](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ODB.html) |
| `AWS::Omics` | 9 | [Template Reference AWS::Omics](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Omics.html) |
| `AWS::OpenSearch` | 1 | [Template Reference AWS::OpenSearch](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OpenSearch.html) |
| `AWS::OpenSearchMemory` | 1 | [Template Reference AWS::OpenSearchMemory](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OpenSearchMemory.html) |
| `AWS::OpenSearchServerless` | 9 | [Template Reference AWS::OpenSearchServerless](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OpenSearchServerless.html) |
| `AWS::OpenSearchService` | 3 | [Template Reference AWS::OpenSearchService](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OpenSearchService.html) |
| `AWS::OpsWorks` | 7 | [Template Reference AWS::OpsWorks](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OpsWorks.html) |
| `AWS::Organizations` | 5 | [Template Reference AWS::Organizations](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Organizations.html) |
| `AWS::OSIS` | 2 | [Template Reference AWS::OSIS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OSIS.html) |
| `AWS::Outposts` | 2 | [Template Reference AWS::Outposts](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Outposts.html) |
| `AWS::Panorama` | 3 | [Template Reference AWS::Panorama](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Panorama.html) |
| `AWS::PaymentCryptography` | 2 | [Template Reference AWS::PaymentCryptography](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PaymentCryptography.html) |
| `AWS::PCAConnectorAD` | 5 | [Template Reference AWS::PCAConnectorAD](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PCAConnectorAD.html) |
| `AWS::PCAConnectorSCEP` | 2 | [Template Reference AWS::PCAConnectorSCEP](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PCAConnectorSCEP.html) |
| `AWS::PCS` | 3 | [Template Reference AWS::PCS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PCS.html) |
| `AWS::Personalize` | 9 | [Template Reference AWS::Personalize](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Personalize.html) |
| `AWS::PI` | 1 | [Template Reference AWS::PI](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PI.html) |
| `AWS::Pinpoint` | 19 | [Template Reference AWS::Pinpoint](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Pinpoint.html) |
| `AWS::PinpointEmail` | 4 | [Template Reference AWS::PinpointEmail](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PinpointEmail.html) |
| `AWS::Pipes` | 1 | [Template Reference AWS::Pipes](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Pipes.html) |
| `AWS::Polly` | 1 | [Template Reference AWS::Polly](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Polly.html) |
| `AWS::PricingPlanManager` | 1 | [Template Reference AWS::PricingPlanManager](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PricingPlanManager.html) |
| `AWS::Proton` | 3 | [Template Reference AWS::Proton](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Proton.html) |
| `AWS::QBusiness` | 8 | [Template Reference AWS::QBusiness](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_QBusiness.html) |
| `AWS::QLDB` | 2 | [Template Reference AWS::QLDB](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_QLDB.html) |
| `AWS::QuickSight` | 26 | [Template Reference AWS::QuickSight](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_QuickSight.html) |
| `AWS::RAM` | 6 | [Template Reference AWS::RAM](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RAM.html) |
| `AWS::Rbin` | 1 | [Template Reference AWS::Rbin](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Rbin.html) |
| `AWS::RDS` | 20 | [Template Reference AWS::RDS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RDS.html) |
| `AWS::Redshift` | 16 | [Template Reference AWS::Redshift](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Redshift.html) |
| `AWS::RedshiftServerless` | 4 | [Template Reference AWS::RedshiftServerless](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RedshiftServerless.html) |
| `AWS::RefactorSpaces` | 4 | [Template Reference AWS::RefactorSpaces](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RefactorSpaces.html) |
| `AWS::Rekognition` | 4 | [Template Reference AWS::Rekognition](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Rekognition.html) |
| `AWS::ResilienceHub` | 2 | [Template Reference AWS::ResilienceHub](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ResilienceHub.html) |
| `AWS::ResilienceHubV2` | 6 | [Template Reference AWS::ResilienceHubV2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ResilienceHubV2.html) |
| `AWS::ResourceExplorer2` | 3 | [Template Reference AWS::ResourceExplorer2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ResourceExplorer2.html) |
| `AWS::ResourceGroups` | 2 | [Template Reference AWS::ResourceGroups](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ResourceGroups.html) |
| `AWS::RoboMaker` | 6 | [Template Reference AWS::RoboMaker](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RoboMaker.html) |
| `AWS::RolesAnywhere` | 3 | [Template Reference AWS::RolesAnywhere](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RolesAnywhere.html) |
| `AWS::Route53` | 13 | [Template Reference AWS::Route53](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53.html) |
| `AWS::Route53GlobalResolver` | 8 | [Template Reference AWS::Route53GlobalResolver](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53GlobalResolver.html) |
| `AWS::Route53Profiles` | 3 | [Template Reference AWS::Route53Profiles](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53Profiles.html) |
| `AWS::Route53RecoveryControl` | 4 | [Template Reference AWS::Route53RecoveryControl](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53RecoveryControl.html) |
| `AWS::Route53RecoveryReadiness` | 4 | [Template Reference AWS::Route53RecoveryReadiness](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53RecoveryReadiness.html) |
| `AWS::Route53Resolver` | 12 | [Template Reference AWS::Route53Resolver](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53Resolver.html) |
| `AWS::RTBFabric` | 6 | [Template Reference AWS::RTBFabric](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RTBFabric.html) |
| `AWS::RUM` | 1 | [Template Reference AWS::RUM](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RUM.html) |
| `AWS::S3` | 10 | [Template Reference AWS::S3](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3.html) |
| `AWS::S3Express` | 3 | [Template Reference AWS::S3Express](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3Express.html) |
| `AWS::S3Files` | 4 | [Template Reference AWS::S3Files](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3Files.html) |
| `AWS::S3ObjectLambda` | 2 | [Template Reference AWS::S3ObjectLambda](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3ObjectLambda.html) |
| `AWS::S3Outposts` | 4 | [Template Reference AWS::S3Outposts](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3Outposts.html) |
| `AWS::S3Tables` | 6 | [Template Reference AWS::S3Tables](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3Tables.html) |
| `AWS::S3Vectors` | 3 | [Template Reference AWS::S3Vectors](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3Vectors.html) |
| `AWS::SageMaker` | 52 | [Template Reference AWS::SageMaker](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SageMaker.html) |
| `AWS::Scheduler` | 2 | [Template Reference AWS::Scheduler](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Scheduler.html) |
| `AWS::SCN` | 4 | [Template Reference AWS::SCN](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SCN.html) |
| `AWS::SDB` | 1 | [Template Reference AWS::SDB](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SDB.html) |
| `AWS::SecretsManager` | 4 | [Template Reference AWS::SecretsManager](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SecretsManager.html) |
| `AWS::SecurityAgent` | 8 | [Template Reference AWS::SecurityAgent](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SecurityAgent.html) |
| `AWS::SecurityHub` | 17 | [Template Reference AWS::SecurityHub](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SecurityHub.html) |
| `AWS::SecurityLake` | 4 | [Template Reference AWS::SecurityLake](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SecurityLake.html) |
| `AWS::Serverless` | 14 | [Template Reference AWS::Serverless](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Serverless.html) |
| `AWS::ServerlessRepo` | 1 | [Template Reference AWS::ServerlessRepo](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ServerlessRepo.html) |
| `AWS::ServiceCatalog` | 16 | [Template Reference AWS::ServiceCatalog](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ServiceCatalog.html) |
| `AWS::ServiceCatalogAppRegistry` | 4 | [Template Reference AWS::ServiceCatalogAppRegistry](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ServiceCatalogAppRegistry.html) |
| `AWS::ServiceDiscovery` | 5 | [Template Reference AWS::ServiceDiscovery](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ServiceDiscovery.html) |
| `AWS::SES` | 22 | [Template Reference AWS::SES](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SES.html) |
| `AWS::Shield` | 4 | [Template Reference AWS::Shield](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Shield.html) |
| `AWS::Signer` | 2 | [Template Reference AWS::Signer](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Signer.html) |
| `AWS::SimSpaceWeaver` | 1 | [Template Reference AWS::SimSpaceWeaver](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SimSpaceWeaver.html) |
| `AWS::SMSVOICE` | 12 | [Template Reference AWS::SMSVOICE](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SMSVOICE.html) |
| `AWS::SNS` | 4 | [Template Reference AWS::SNS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SNS.html) |
| `AWS::SQS` | 3 | [Template Reference AWS::SQS](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SQS.html) |
| `AWS::SSM` | 13 | [Template Reference AWS::SSM](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSM.html) |
| `AWS::SSMContacts` | 4 | [Template Reference AWS::SSMContacts](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSMContacts.html) |
| `AWS::SSMGuiConnect` | 1 | [Template Reference AWS::SSMGuiConnect](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSMGuiConnect.html) |
| `AWS::SSMIncidents` | 2 | [Template Reference AWS::SSMIncidents](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSMIncidents.html) |
| `AWS::SSMQuickSetup` | 2 | [Template Reference AWS::SSMQuickSetup](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSMQuickSetup.html) |
| `AWS::SSO` | 7 | [Template Reference AWS::SSO](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSO.html) |
| `AWS::StepFunctions` | 4 | [Template Reference AWS::StepFunctions](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_StepFunctions.html) |
| `AWS::StorageGateway` | 5 | [Template Reference AWS::StorageGateway](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_StorageGateway.html) |
| `AWS::SupportApp` | 3 | [Template Reference AWS::SupportApp](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SupportApp.html) |
| `AWS::SupportAuthZ` | 1 | [Template Reference AWS::SupportAuthZ](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SupportAuthZ.html) |
| `AWS::Synthetics` | 2 | [Template Reference AWS::Synthetics](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Synthetics.html) |
| `AWS::SystemsManagerSAP` | 1 | [Template Reference AWS::SystemsManagerSAP](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SystemsManagerSAP.html) |
| `AWS::Textract` | 1 | [Template Reference AWS::Textract](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Textract.html) |
| `AWS::Timestream` | 6 | [Template Reference AWS::Timestream](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Timestream.html) |
| `AWS::Transcribe` | 4 | [Template Reference AWS::Transcribe](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Transcribe.html) |
| `AWS::Transfer` | 9 | [Template Reference AWS::Transfer](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Transfer.html) |
| `AWS::Translate` | 2 | [Template Reference AWS::Translate](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Translate.html) |
| `AWS::UXC` | 1 | [Template Reference AWS::UXC](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_UXC.html) |
| `AWS::VerifiedPermissions` | 5 | [Template Reference AWS::VerifiedPermissions](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_VerifiedPermissions.html) |
| `AWS::VoiceID` | 1 | [Template Reference AWS::VoiceID](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_VoiceID.html) |
| `AWS::VpcLattice` | 14 | [Template Reference AWS::VpcLattice](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_VpcLattice.html) |
| `AWS::WAF` | 7 | [Template Reference AWS::WAF](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WAF.html) |
| `AWS::WAFRegional` | 11 | [Template Reference AWS::WAFRegional](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WAFRegional.html) |
| `AWS::WAFv2` | 6 | [Template Reference AWS::WAFv2](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WAFv2.html) |
| `AWS::WellArchitected` | 9 | [Template Reference AWS::WellArchitected](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WellArchitected.html) |
| `AWS::Wickr` | 1 | [Template Reference AWS::Wickr](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Wickr.html) |
| `AWS::Wisdom` | 14 | [Template Reference AWS::Wisdom](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Wisdom.html) |
| `AWS::WorkSpaces` | 5 | [Template Reference AWS::WorkSpaces](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WorkSpaces.html) |
| `AWS::WorkspacesInstances` | 3 | [Template Reference AWS::WorkspacesInstances](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WorkspacesInstances.html) |
| `AWS::WorkSpacesThinClient` | 1 | [Template Reference AWS::WorkSpacesThinClient](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WorkSpacesThinClient.html) |
| `AWS::WorkSpacesWeb` | 10 | [Template Reference AWS::WorkSpacesWeb](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WorkSpacesWeb.html) |
| `AWS::XRay` | 4 | [Template Reference AWS::XRay](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_XRay.html) |

**Total: 323 namespace service, 2002 resource type.**

### Daftar lengkap resource type per service

Klik nama service untuk membuka daftarnya; setiap resource type tertaut ke halaman resmi propertinya (sintaks YAML/JSON, properti wajib/opsional, perilaku update, nilai `Ref`, dan atribut `Fn::GetAtt`).

<details>
<summary><strong>Alexa::ASK</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/Alexa_ASK.html">halaman resmi service</a></summary>

- [`Alexa::ASK::Skill`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ask-skill.html)

</details>

<details>
<summary><strong>AMZN::SDC</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AMZN_SDC.html">halaman resmi service</a></summary>

- [`AMZN::SDC::Deployment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sdc-deployment.html)

</details>

<details>
<summary><strong>AWS::AccessAnalyzer</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AccessAnalyzer.html">halaman resmi service</a></summary>

- [`AWS::AccessAnalyzer::Analyzer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-accessanalyzer-analyzer.html)
- [`AWS::AccessAnalyzer::ArchiveRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-accessanalyzer-archiverule.html)

</details>

<details>
<summary><strong>AWS::AccountAccess</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AccountAccess.html">halaman resmi service</a></summary>

- [`AWS::AccountAccess::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-accountaccess-application.html)
- [`AWS::AccountAccess::Entitlement`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-accountaccess-entitlement.html)

</details>

<details>
<summary><strong>AWS::ACMPCA</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ACMPCA.html">halaman resmi service</a></summary>

- [`AWS::ACMPCA::Certificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-acmpca-certificate.html)
- [`AWS::ACMPCA::CertificateAuthority`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-acmpca-certificateauthority.html)
- [`AWS::ACMPCA::CertificateAuthorityActivation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-acmpca-certificateauthorityactivation.html)
- [`AWS::ACMPCA::Permission`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-acmpca-permission.html)

</details>

<details>
<summary><strong>AWS::AgentRegistry</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AgentRegistry.html">halaman resmi service</a></summary>

- [`AWS::AgentRegistry::Publisher`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-agentregistry-publisher.html)
- [`AWS::AgentRegistry::Registry`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-agentregistry-registry.html)
- [`AWS::AgentRegistry::RegistryRecord`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-agentregistry-registryrecord.html)

</details>

<details>
<summary><strong>AWS::AIOps</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AIOps.html">halaman resmi service</a></summary>

- [`AWS::AIOps::InvestigationGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-aiops-investigationgroup.html)

</details>

<details>
<summary><strong>AWS::AmazonMQ</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AmazonMQ.html">halaman resmi service</a></summary>

- [`AWS::AmazonMQ::Broker`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amazonmq-broker.html)
- [`AWS::AmazonMQ::Configuration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amazonmq-configuration.html)
- [`AWS::AmazonMQ::ConfigurationAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amazonmq-configurationassociation.html)

</details>

<details>
<summary><strong>AWS::Amplify</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Amplify.html">halaman resmi service</a></summary>

- [`AWS::Amplify::App`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplify-app.html)
- [`AWS::Amplify::Branch`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplify-branch.html)
- [`AWS::Amplify::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplify-domain.html)
- [`AWS::Amplify::Webhook`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplify-webhook.html)

</details>

<details>
<summary><strong>AWS::AmplifyGen3</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AmplifyGen3.html">halaman resmi service</a></summary>

- [`AWS::AmplifyGen3::App`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplifygen3-app.html)
- [`AWS::AmplifyGen3::DomainAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplifygen3-domainassociation.html)
- [`AWS::AmplifyGen3::Environment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplifygen3-environment.html)
- [`AWS::AmplifyGen3::IntegrationConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplifygen3-integrationconfiguration.html)
- [`AWS::AmplifyGen3::IntegrationConnection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplifygen3-integrationconnection.html)
- [`AWS::AmplifyGen3::NetworkConnector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplifygen3-networkconnector.html)

</details>

<details>
<summary><strong>AWS::AmplifyUIBuilder</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AmplifyUIBuilder.html">halaman resmi service</a></summary>

- [`AWS::AmplifyUIBuilder::Component`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplifyuibuilder-component.html)
- [`AWS::AmplifyUIBuilder::Form`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplifyuibuilder-form.html)
- [`AWS::AmplifyUIBuilder::Theme`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-amplifyuibuilder-theme.html)

</details>

<details>
<summary><strong>AWS::ApiGateway</strong> - 22 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ApiGateway.html">halaman resmi service</a></summary>

- [`AWS::ApiGateway::Account`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-account.html)
- [`AWS::ApiGateway::ApiKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-apikey.html)
- [`AWS::ApiGateway::Authorizer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-authorizer.html)
- [`AWS::ApiGateway::BasePathMapping`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-basepathmapping.html)
- [`AWS::ApiGateway::BasePathMappingV2`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-basepathmappingv2.html)
- [`AWS::ApiGateway::ClientCertificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-clientcertificate.html)
- [`AWS::ApiGateway::Deployment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-deployment.html)
- [`AWS::ApiGateway::DocumentationPart`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-documentationpart.html)
- [`AWS::ApiGateway::DocumentationVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-documentationversion.html)
- [`AWS::ApiGateway::DomainName`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-domainname.html)
- [`AWS::ApiGateway::DomainNameAccessAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-domainnameaccessassociation.html)
- [`AWS::ApiGateway::DomainNameV2`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-domainnamev2.html)
- [`AWS::ApiGateway::GatewayResponse`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-gatewayresponse.html)
- [`AWS::ApiGateway::Method`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-method.html)
- [`AWS::ApiGateway::Model`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-model.html)
- [`AWS::ApiGateway::RequestValidator`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-requestvalidator.html)
- [`AWS::ApiGateway::Resource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-resource.html)
- [`AWS::ApiGateway::RestApi`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-restapi.html)
- [`AWS::ApiGateway::Stage`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-stage.html)
- [`AWS::ApiGateway::UsagePlan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-usageplan.html)
- [`AWS::ApiGateway::UsagePlanKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-usageplankey.html)
- [`AWS::ApiGateway::VpcLink`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigateway-vpclink.html)

</details>

<details>
<summary><strong>AWS::ApiGatewayV2</strong> - 15 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ApiGatewayV2.html">halaman resmi service</a></summary>

- [`AWS::ApiGatewayV2::Api`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-api.html)
- [`AWS::ApiGatewayV2::ApiGatewayManagedOverrides`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-apigatewaymanagedoverrides.html)
- [`AWS::ApiGatewayV2::ApiMapping`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-apimapping.html)
- [`AWS::ApiGatewayV2::Authorizer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-authorizer.html)
- [`AWS::ApiGatewayV2::Deployment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-deployment.html)
- [`AWS::ApiGatewayV2::DomainName`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-domainname.html)
- [`AWS::ApiGatewayV2::Integration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-integration.html)
- [`AWS::ApiGatewayV2::IntegrationResponse`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-integrationresponse.html)
- [`AWS::ApiGatewayV2::Model`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-model.html)
- [`AWS::ApiGatewayV2::PortalProduct`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-portalproduct.html)
- [`AWS::ApiGatewayV2::Route`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-route.html)
- [`AWS::ApiGatewayV2::RouteResponse`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-routeresponse.html)
- [`AWS::ApiGatewayV2::RoutingRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-routingrule.html)
- [`AWS::ApiGatewayV2::Stage`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-stage.html)
- [`AWS::ApiGatewayV2::VpcLink`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apigatewayv2-vpclink.html)

</details>

<details>
<summary><strong>AWS::APIPortal</strong> - 12 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_APIPortal.html">halaman resmi service</a></summary>

- [`AWS::APIPortal::DiscoveryConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-discoveryconfiguration.html)
- [`AWS::APIPortal::DiscoveryEnablement`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-discoveryenablement.html)
- [`AWS::APIPortal::ManagedApi`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-managedapi.html)
- [`AWS::APIPortal::OrganizationDiscoveryConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-organizationdiscoveryconfiguration.html)
- [`AWS::APIPortal::Portal`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-portal.html)
- [`AWS::APIPortal::PortalPublication`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-portalpublication.html)
- [`AWS::APIPortal::Product`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-product.html)
- [`AWS::APIPortal::ProductApiPage`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-productapipage.html)
- [`AWS::APIPortal::ProductDisplayOrder`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-productdisplayorder.html)
- [`AWS::APIPortal::ProductManagedApiAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-productmanagedapiassociation.html)
- [`AWS::APIPortal::ProductPage`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-productpage.html)
- [`AWS::APIPortal::ProductSharingPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apiportal-productsharingpolicy.html)

</details>

<details>
<summary><strong>AWS::AppConfig</strong> - 10 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppConfig.html">halaman resmi service</a></summary>

- [`AWS::AppConfig::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appconfig-application.html)
- [`AWS::AppConfig::ConfigurationProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appconfig-configurationprofile.html)
- [`AWS::AppConfig::Deployment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appconfig-deployment.html)
- [`AWS::AppConfig::DeploymentStrategy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appconfig-deploymentstrategy.html)
- [`AWS::AppConfig::Environment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appconfig-environment.html)
- [`AWS::AppConfig::ExperimentDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appconfig-experimentdefinition.html)
- [`AWS::AppConfig::ExperimentRun`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appconfig-experimentrun.html)
- [`AWS::AppConfig::Extension`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appconfig-extension.html)
- [`AWS::AppConfig::ExtensionAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appconfig-extensionassociation.html)
- [`AWS::AppConfig::HostedConfigurationVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appconfig-hostedconfigurationversion.html)

</details>

<details>
<summary><strong>AWS::AppFabric</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppFabric.html">halaman resmi service</a></summary>

- [`AWS::AppFabric::AppAuthorization`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appfabric-appauthorization.html)
- [`AWS::AppFabric::AppBundle`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appfabric-appbundle.html)
- [`AWS::AppFabric::Ingestion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appfabric-ingestion.html)
- [`AWS::AppFabric::IngestionDestination`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appfabric-ingestiondestination.html)

</details>

<details>
<summary><strong>AWS::AppFlow</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppFlow.html">halaman resmi service</a></summary>

- [`AWS::AppFlow::Connector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appflow-connector.html)
- [`AWS::AppFlow::ConnectorProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appflow-connectorprofile.html)
- [`AWS::AppFlow::Flow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appflow-flow.html)

</details>

<details>
<summary><strong>AWS::AppIntegrations</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppIntegrations.html">halaman resmi service</a></summary>

- [`AWS::AppIntegrations::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appintegrations-application.html)
- [`AWS::AppIntegrations::DataIntegration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appintegrations-dataintegration.html)
- [`AWS::AppIntegrations::EventIntegration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appintegrations-eventintegration.html)

</details>

<details>
<summary><strong>AWS::ApplicationAutoScaling</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ApplicationAutoScaling.html">halaman resmi service</a></summary>

- [`AWS::ApplicationAutoScaling::ScalableTarget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-applicationautoscaling-scalabletarget.html)
- [`AWS::ApplicationAutoScaling::ScalingPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-applicationautoscaling-scalingpolicy.html)

</details>

<details>
<summary><strong>AWS::ApplicationInsights</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ApplicationInsights.html">halaman resmi service</a></summary>

- [`AWS::ApplicationInsights::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-applicationinsights-application.html)

</details>

<details>
<summary><strong>AWS::ApplicationSignals</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ApplicationSignals.html">halaman resmi service</a></summary>

- [`AWS::ApplicationSignals::Discovery`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-applicationsignals-discovery.html)
- [`AWS::ApplicationSignals::GroupingConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-applicationsignals-groupingconfiguration.html)
- [`AWS::ApplicationSignals::InstrumentationConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-applicationsignals-instrumentationconfig.html)
- [`AWS::ApplicationSignals::ServiceLevelObjective`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-applicationsignals-servicelevelobjective.html)

</details>

<details>
<summary><strong>AWS::AppMesh</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppMesh.html">halaman resmi service</a></summary>

- [`AWS::AppMesh::GatewayRoute`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appmesh-gatewayroute.html)
- [`AWS::AppMesh::Mesh`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appmesh-mesh.html)
- [`AWS::AppMesh::Route`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appmesh-route.html)
- [`AWS::AppMesh::VirtualGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appmesh-virtualgateway.html)
- [`AWS::AppMesh::VirtualNode`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appmesh-virtualnode.html)
- [`AWS::AppMesh::VirtualRouter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appmesh-virtualrouter.html)
- [`AWS::AppMesh::VirtualService`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appmesh-virtualservice.html)

</details>

<details>
<summary><strong>AWS::AppRunner</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppRunner.html">halaman resmi service</a></summary>

- [`AWS::AppRunner::AutoScalingConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apprunner-autoscalingconfiguration.html)
- [`AWS::AppRunner::ObservabilityConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apprunner-observabilityconfiguration.html)
- [`AWS::AppRunner::Service`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apprunner-service.html)
- [`AWS::AppRunner::VpcConnector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apprunner-vpcconnector.html)
- [`AWS::AppRunner::VpcIngressConnection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apprunner-vpcingressconnection.html)

</details>

<details>
<summary><strong>AWS::AppStream</strong> - 13 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppStream.html">halaman resmi service</a></summary>

- [`AWS::AppStream::AppBlock`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-appblock.html)
- [`AWS::AppStream::AppBlockBuilder`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-appblockbuilder.html)
- [`AWS::AppStream::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-application.html)
- [`AWS::AppStream::ApplicationEntitlementAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-applicationentitlementassociation.html)
- [`AWS::AppStream::ApplicationFleetAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-applicationfleetassociation.html)
- [`AWS::AppStream::DirectoryConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-directoryconfig.html)
- [`AWS::AppStream::Entitlement`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-entitlement.html)
- [`AWS::AppStream::Fleet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-fleet.html)
- [`AWS::AppStream::ImageBuilder`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-imagebuilder.html)
- [`AWS::AppStream::Stack`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-stack.html)
- [`AWS::AppStream::StackFleetAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-stackfleetassociation.html)
- [`AWS::AppStream::StackUserAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-stackuserassociation.html)
- [`AWS::AppStream::User`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appstream-user.html)

</details>

<details>
<summary><strong>AWS::AppSync</strong> - 13 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppSync.html">halaman resmi service</a></summary>

- [`AWS::AppSync::Api`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-api.html)
- [`AWS::AppSync::ApiCache`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-apicache.html)
- [`AWS::AppSync::ApiKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-apikey.html)
- [`AWS::AppSync::ChannelNamespace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-channelnamespace.html)
- [`AWS::AppSync::DataSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-datasource.html)
- [`AWS::AppSync::DomainName`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-domainname.html)
- [`AWS::AppSync::DomainNameApiAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-domainnameapiassociation.html)
- [`AWS::AppSync::FunctionConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-functionconfiguration.html)
- [`AWS::AppSync::GraphQLApi`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-graphqlapi.html)
- [`AWS::AppSync::GraphQLSchema`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-graphqlschema.html)
- [`AWS::AppSync::Resolver`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-resolver.html)
- [`AWS::AppSync::SourceApiAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-sourceapiassociation.html)
- [`AWS::AppSync::Type`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-appsync-type.html)

</details>

<details>
<summary><strong>AWS::AppTest</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AppTest.html">halaman resmi service</a></summary>

- [`AWS::AppTest::TestCase`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-apptest-testcase.html)

</details>

<details>
<summary><strong>AWS::APS</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_APS.html">halaman resmi service</a></summary>

- [`AWS::APS::AnomalyDetector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-aps-anomalydetector.html)
- [`AWS::APS::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-aps-resourcepolicy.html)
- [`AWS::APS::RuleGroupsNamespace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-aps-rulegroupsnamespace.html)
- [`AWS::APS::Scraper`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-aps-scraper.html)
- [`AWS::APS::Workspace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-aps-workspace.html)

</details>

<details>
<summary><strong>AWS::ARCRegionSwitch</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ARCRegionSwitch.html">halaman resmi service</a></summary>

- [`AWS::ARCRegionSwitch::Plan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-arcregionswitch-plan.html)

</details>

<details>
<summary><strong>AWS::ARCZonalShift</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ARCZonalShift.html">halaman resmi service</a></summary>

- [`AWS::ARCZonalShift::AutoshiftObserverNotificationStatus`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-arczonalshift-autoshiftobservernotificationstatus.html)
- [`AWS::ARCZonalShift::ZonalAutoshiftConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-arczonalshift-zonalautoshiftconfiguration.html)

</details>

<details>
<summary><strong>AWS::Assurance</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Assurance.html">halaman resmi service</a></summary>

- [`AWS::Assurance::Environment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-assurance-environment.html)

</details>

<details>
<summary><strong>AWS::Athena</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Athena.html">halaman resmi service</a></summary>

- [`AWS::Athena::CapacityReservation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-athena-capacityreservation.html)
- [`AWS::Athena::DataCatalog`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-athena-datacatalog.html)
- [`AWS::Athena::NamedQuery`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-athena-namedquery.html)
- [`AWS::Athena::PreparedStatement`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-athena-preparedstatement.html)
- [`AWS::Athena::SystemTables`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-athena-systemtables.html)
- [`AWS::Athena::WorkGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-athena-workgroup.html)

</details>

<details>
<summary><strong>AWS::AuditManager</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AuditManager.html">halaman resmi service</a></summary>

- [`AWS::AuditManager::Assessment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-auditmanager-assessment.html)
- [`AWS::AuditManager::AssessmentFramework`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-auditmanager-assessmentframework.html)
- [`AWS::AuditManager::Control`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-auditmanager-control.html)

</details>

<details>
<summary><strong>AWS::AutoScaling</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AutoScaling.html">halaman resmi service</a></summary>

- [`AWS::AutoScaling::AutoScalingGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-autoscaling-autoscalinggroup.html)
- [`AWS::AutoScaling::LaunchConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-autoscaling-launchconfiguration.html)
- [`AWS::AutoScaling::LifecycleHook`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-autoscaling-lifecyclehook.html)
- [`AWS::AutoScaling::ScalingPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-autoscaling-scalingpolicy.html)
- [`AWS::AutoScaling::ScheduledAction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-autoscaling-scheduledaction.html)
- [`AWS::AutoScaling::WarmPool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-autoscaling-warmpool.html)

</details>

<details>
<summary><strong>AWS::AutoScalingPlans</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AutoScalingPlans.html">halaman resmi service</a></summary>

- [`AWS::AutoScalingPlans::ScalingPlan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-autoscalingplans-scalingplan.html)

</details>

<details>
<summary><strong>AWS::AWSExternalAnthropic</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_AWSExternalAnthropic.html">halaman resmi service</a></summary>

- [`AWS::AWSExternalAnthropic::Workspace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-awsexternalanthropic-workspace.html)

</details>

<details>
<summary><strong>AWS::B2BI</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_B2BI.html">halaman resmi service</a></summary>

- [`AWS::B2BI::Capability`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-b2bi-capability.html)
- [`AWS::B2BI::Partnership`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-b2bi-partnership.html)
- [`AWS::B2BI::Profile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-b2bi-profile.html)
- [`AWS::B2BI::Transformer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-b2bi-transformer.html)

</details>

<details>
<summary><strong>AWS::Backup</strong> - 11 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Backup.html">halaman resmi service</a></summary>

- [`AWS::Backup::BackupAccessPoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backup-backupaccesspoint.html)
- [`AWS::Backup::BackupPlan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backup-backupplan.html)
- [`AWS::Backup::BackupSelection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backup-backupselection.html)
- [`AWS::Backup::BackupVault`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backup-backupvault.html)
- [`AWS::Backup::Framework`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backup-framework.html)
- [`AWS::Backup::LegalHold`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backup-legalhold.html)
- [`AWS::Backup::LogicallyAirGappedBackupVault`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backup-logicallyairgappedbackupvault.html)
- [`AWS::Backup::ReportPlan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backup-reportplan.html)
- [`AWS::Backup::RestoreTestingPlan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backup-restoretestingplan.html)
- [`AWS::Backup::RestoreTestingSelection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backup-restoretestingselection.html)
- [`AWS::Backup::TieringConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backup-tieringconfiguration.html)

</details>

<details>
<summary><strong>AWS::BackupExternal</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BackupExternal.html">halaman resmi service</a></summary>

- [`AWS::BackupExternal::Appliance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backupexternal-appliance.html)
- [`AWS::BackupExternal::ApplianceNode`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backupexternal-appliancenode.html)
- [`AWS::BackupExternal::ResourceProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backupexternal-resourceprovider.html)
- [`AWS::BackupExternal::ResourceTarget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backupexternal-resourcetarget.html)

</details>

<details>
<summary><strong>AWS::BackupGateway</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BackupGateway.html">halaman resmi service</a></summary>

- [`AWS::BackupGateway::Hypervisor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-backupgateway-hypervisor.html)

</details>

<details>
<summary><strong>AWS::Batch</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Batch.html">halaman resmi service</a></summary>

- [`AWS::Batch::ComputeEnvironment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-batch-computeenvironment.html)
- [`AWS::Batch::ConsumableResource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-batch-consumableresource.html)
- [`AWS::Batch::JobDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-batch-jobdefinition.html)
- [`AWS::Batch::JobQueue`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-batch-jobqueue.html)
- [`AWS::Batch::QuotaShare`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-batch-quotashare.html)
- [`AWS::Batch::SchedulingPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-batch-schedulingpolicy.html)
- [`AWS::Batch::ServiceEnvironment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-batch-serviceenvironment.html)

</details>

<details>
<summary><strong>AWS::BCM</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BCM.html">halaman resmi service</a></summary>

- [`AWS::BCM::Dashboard`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bcm-dashboard.html)
- [`AWS::BCM::ScheduledReport`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bcm-scheduledreport.html)

</details>

<details>
<summary><strong>AWS::BCMDataExports</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BCMDataExports.html">halaman resmi service</a></summary>

- [`AWS::BCMDataExports::Export`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bcmdataexports-export.html)

</details>

<details>
<summary><strong>AWS::BcmPricingCalculator</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BcmPricingCalculator.html">halaman resmi service</a></summary>

- [`AWS::BcmPricingCalculator::BillEstimate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bcmpricingcalculator-billestimate.html)
- [`AWS::BcmPricingCalculator::BillScenario`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bcmpricingcalculator-billscenario.html)
- [`AWS::BcmPricingCalculator::WorkloadEstimate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bcmpricingcalculator-workloadestimate.html)

</details>

<details>
<summary><strong>AWS::Bedrock</strong> - 23 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Bedrock.html">halaman resmi service</a></summary>

- [`AWS::Bedrock::Agent`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-agent.html)
- [`AWS::Bedrock::AgentAlias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-agentalias.html)
- [`AWS::Bedrock::ApplicationInferenceProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-applicationinferenceprofile.html)
- [`AWS::Bedrock::AutomatedReasoningPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-automatedreasoningpolicy.html)
- [`AWS::Bedrock::AutomatedReasoningPolicyVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-automatedreasoningpolicyversion.html)
- [`AWS::Bedrock::Blueprint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-blueprint.html)
- [`AWS::Bedrock::DataAutomationLibrary`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-dataautomationlibrary.html)
- [`AWS::Bedrock::DataAutomationProject`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-dataautomationproject.html)
- [`AWS::Bedrock::DataSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-datasource.html)
- [`AWS::Bedrock::EnforcedGuardrailConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-enforcedguardrailconfiguration.html)
- [`AWS::Bedrock::Flow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-flow.html)
- [`AWS::Bedrock::FlowAlias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-flowalias.html)
- [`AWS::Bedrock::FlowVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-flowversion.html)
- [`AWS::Bedrock::Guardrail`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-guardrail.html)
- [`AWS::Bedrock::GuardrailVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-guardrailversion.html)
- [`AWS::Bedrock::IntelligentPromptRouter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-intelligentpromptrouter.html)
- [`AWS::Bedrock::KnowledgeBase`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-knowledgebase.html)
- [`AWS::Bedrock::KnowledgeBasePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-knowledgebasepolicy.html)
- [`AWS::Bedrock::Prompt`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-prompt.html)
- [`AWS::Bedrock::PromptVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-promptversion.html)
- [`AWS::Bedrock::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-resourcepolicy.html)
- [`AWS::Bedrock::RetrievalInstruction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-retrievalinstruction.html)
- [`AWS::Bedrock::Session`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrock-session.html)

</details>

<details>
<summary><strong>AWS::BedrockAgentCore</strong> - 27 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BedrockAgentCore.html">halaman resmi service</a></summary>

- [`AWS::BedrockAgentCore::ApiKeyCredentialProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-apikeycredentialprovider.html)
- [`AWS::BedrockAgentCore::BrowserCustom`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-browsercustom.html)
- [`AWS::BedrockAgentCore::BrowserProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-browserprofile.html)
- [`AWS::BedrockAgentCore::CapacityProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-capacityprovider.html)
- [`AWS::BedrockAgentCore::CodeInterpreterCustom`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-codeinterpretercustom.html)
- [`AWS::BedrockAgentCore::ConfigurationBundle`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-configurationbundle.html)
- [`AWS::BedrockAgentCore::ConsentPortal`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-consentportal.html)
- [`AWS::BedrockAgentCore::Dataset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-dataset.html)
- [`AWS::BedrockAgentCore::Evaluator`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-evaluator.html)
- [`AWS::BedrockAgentCore::Gateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-gateway.html)
- [`AWS::BedrockAgentCore::GatewayRateLimit`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-gatewayratelimit.html)
- [`AWS::BedrockAgentCore::GatewayRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-gatewayrule.html)
- [`AWS::BedrockAgentCore::GatewayTarget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-gatewaytarget.html)
- [`AWS::BedrockAgentCore::Harness`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-harness.html)
- [`AWS::BedrockAgentCore::HarnessEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-harnessendpoint.html)
- [`AWS::BedrockAgentCore::Memory`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-memory.html)
- [`AWS::BedrockAgentCore::OAuth2CredentialProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-oauth2credentialprovider.html)
- [`AWS::BedrockAgentCore::OnlineEvaluationConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-onlineevaluationconfig.html)
- [`AWS::BedrockAgentCore::PaymentConnector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-paymentconnector.html)
- [`AWS::BedrockAgentCore::PaymentCredentialProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-paymentcredentialprovider.html)
- [`AWS::BedrockAgentCore::PaymentManager`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-paymentmanager.html)
- [`AWS::BedrockAgentCore::Policy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-policy.html)
- [`AWS::BedrockAgentCore::PolicyEngine`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-policyengine.html)
- [`AWS::BedrockAgentCore::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-resourcepolicy.html)
- [`AWS::BedrockAgentCore::Runtime`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-runtime.html)
- [`AWS::BedrockAgentCore::RuntimeEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-runtimeendpoint.html)
- [`AWS::BedrockAgentCore::WorkloadIdentity`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-workloadidentity.html)

</details>

<details>
<summary><strong>AWS::BedrockMantle</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BedrockMantle.html">halaman resmi service</a></summary>

- [`AWS::BedrockMantle::Project`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockmantle-project.html)

</details>

<details>
<summary><strong>AWS::Billing</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Billing.html">halaman resmi service</a></summary>

- [`AWS::Billing::BillingView`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-billing-billingview.html)

</details>

<details>
<summary><strong>AWS::BillingConductor</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_BillingConductor.html">halaman resmi service</a></summary>

- [`AWS::BillingConductor::BillingGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-billingconductor-billinggroup.html)
- [`AWS::BillingConductor::CustomLineItem`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-billingconductor-customlineitem.html)
- [`AWS::BillingConductor::PricingPlan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-billingconductor-pricingplan.html)
- [`AWS::BillingConductor::PricingRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-billingconductor-pricingrule.html)

</details>

<details>
<summary><strong>AWS::Braket</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Braket.html">halaman resmi service</a></summary>

- [`AWS::Braket::SpendingLimit`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-braket-spendinglimit.html)

</details>

<details>
<summary><strong>AWS::Budgets</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Budgets.html">halaman resmi service</a></summary>

- [`AWS::Budgets::Budget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-budgets-budget.html)
- [`AWS::Budgets::BudgetsAction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-budgets-budgetsaction.html)

</details>

<details>
<summary><strong>AWS::Cases</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Cases.html">halaman resmi service</a></summary>

- [`AWS::Cases::Case`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cases-case.html)
- [`AWS::Cases::CaseRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cases-caserule.html)
- [`AWS::Cases::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cases-domain.html)
- [`AWS::Cases::Field`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cases-field.html)
- [`AWS::Cases::Layout`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cases-layout.html)
- [`AWS::Cases::RelatedItem`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cases-relateditem.html)
- [`AWS::Cases::Template`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cases-template.html)

</details>

<details>
<summary><strong>AWS::Cassandra</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Cassandra.html">halaman resmi service</a></summary>

- [`AWS::Cassandra::Keyspace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cassandra-keyspace.html)
- [`AWS::Cassandra::Table`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cassandra-table.html)
- [`AWS::Cassandra::Type`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cassandra-type.html)

</details>

<details>
<summary><strong>AWS::CDK</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CDK.html">halaman resmi service</a></summary>

- [`AWS::CDK::Metadata`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cdk-metadata.html)

</details>

<details>
<summary><strong>AWS::CE</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CE.html">halaman resmi service</a></summary>

- [`AWS::CE::AnomalyMonitor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ce-anomalymonitor.html)
- [`AWS::CE::AnomalySubscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ce-anomalysubscription.html)
- [`AWS::CE::CostCategory`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ce-costcategory.html)

</details>

<details>
<summary><strong>AWS::CertificateManager</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CertificateManager.html">halaman resmi service</a></summary>

- [`AWS::CertificateManager::Account`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-certificatemanager-account.html)
- [`AWS::CertificateManager::AcmeDomainValidation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-certificatemanager-acmedomainvalidation.html)
- [`AWS::CertificateManager::AcmeEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-certificatemanager-acmeendpoint.html)
- [`AWS::CertificateManager::AcmeExternalAccountBinding`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-certificatemanager-acmeexternalaccountbinding.html)
- [`AWS::CertificateManager::Certificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-certificatemanager-certificate.html)

</details>

<details>
<summary><strong>AWS::Chatbot</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Chatbot.html">halaman resmi service</a></summary>

- [`AWS::Chatbot::CustomAction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chatbot-customaction.html)
- [`AWS::Chatbot::MicrosoftTeamsChannelConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chatbot-microsoftteamschannelconfiguration.html)
- [`AWS::Chatbot::SlackChannelConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chatbot-slackchannelconfiguration.html)

</details>

<details>
<summary><strong>AWS::Chime</strong> - 9 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Chime.html">halaman resmi service</a></summary>

- [`AWS::Chime::AppInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chime-appinstance.html)
- [`AWS::Chime::AppInstanceBot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chime-appinstancebot.html)
- [`AWS::Chime::AppInstanceUser`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chime-appinstanceuser.html)
- [`AWS::Chime::Channel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chime-channel.html)
- [`AWS::Chime::ChannelFlow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chime-channelflow.html)
- [`AWS::Chime::MediaInsightsPipelineConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chime-mediainsightspipelineconfiguration.html)
- [`AWS::Chime::MediaPipelineKinesisVideoStreamPool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chime-mediapipelinekinesisvideostreampool.html)
- [`AWS::Chime::SipMediaApplication`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chime-sipmediaapplication.html)
- [`AWS::Chime::VoiceConnector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-chime-voiceconnector.html)

</details>

<details>
<summary><strong>AWS::CleanRooms</strong> - 9 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CleanRooms.html">halaman resmi service</a></summary>

- [`AWS::CleanRooms::AnalysisTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanrooms-analysistemplate.html)
- [`AWS::CleanRooms::Collaboration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanrooms-collaboration.html)
- [`AWS::CleanRooms::ConfiguredTable`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanrooms-configuredtable.html)
- [`AWS::CleanRooms::ConfiguredTableAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanrooms-configuredtableassociation.html)
- [`AWS::CleanRooms::IdMappingTable`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanrooms-idmappingtable.html)
- [`AWS::CleanRooms::IdNamespaceAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanrooms-idnamespaceassociation.html)
- [`AWS::CleanRooms::IntermediateTable`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanrooms-intermediatetable.html)
- [`AWS::CleanRooms::Membership`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanrooms-membership.html)
- [`AWS::CleanRooms::PrivacyBudgetTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanrooms-privacybudgettemplate.html)

</details>

<details>
<summary><strong>AWS::CleanRoomsML</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CleanRoomsML.html">halaman resmi service</a></summary>

- [`AWS::CleanRoomsML::ConfiguredModelAlgorithm`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanroomsml-configuredmodelalgorithm.html)
- [`AWS::CleanRoomsML::ConfiguredModelAlgorithmAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanroomsml-configuredmodelalgorithmassociation.html)
- [`AWS::CleanRoomsML::TrainingDataset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cleanroomsml-trainingdataset.html)

</details>

<details>
<summary><strong>AWS::Cloud9</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Cloud9.html">halaman resmi service</a></summary>

- [`AWS::Cloud9::EnvironmentEC2`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloud9-environmentec2.html)

</details>

<details>
<summary><strong>AWS::CloudExtensions</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudExtensions.html">halaman resmi service</a></summary>

- [`AWS::CloudExtensions::Profile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudextensions-profile.html)
- [`AWS::CloudExtensions::ProfileEntry`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudextensions-profileentry.html)

</details>

<details>
<summary><strong>AWS::CloudFormation</strong> - 21 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudFormation.html">halaman resmi service</a></summary>

- [`AWS::CloudFormation::ChangeSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-changeset.html)
- [`AWS::CloudFormation::CustomResource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-customresource.html)
- [`AWS::CloudFormation::GeneratedTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-generatedtemplate.html)
- [`AWS::CloudFormation::GuardHook`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-guardhook.html)
- [`AWS::CloudFormation::HookDefaultVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-hookdefaultversion.html)
- [`AWS::CloudFormation::HookTypeConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-hooktypeconfig.html)
- [`AWS::CloudFormation::HookVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-hookversion.html)
- [`AWS::CloudFormation::LambdaHook`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-lambdahook.html)
- [`AWS::CloudFormation::Macro`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-macro.html)
- [`AWS::CloudFormation::ModuleDefaultVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-moduledefaultversion.html)
- [`AWS::CloudFormation::ModuleVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-moduleversion.html)
- [`AWS::CloudFormation::PublicTypeVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-publictypeversion.html)
- [`AWS::CloudFormation::Publisher`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-publisher.html)
- [`AWS::CloudFormation::ResourceDefaultVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-resourcedefaultversion.html)
- [`AWS::CloudFormation::ResourceVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-resourceversion.html)
- [`AWS::CloudFormation::Stack`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-stack.html)
- [`AWS::CloudFormation::StackSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-stackset.html)
- [`AWS::CloudFormation::TypeActivation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-typeactivation.html)
- [`AWS::CloudFormation::TypePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-typepolicy.html)
- [`AWS::CloudFormation::WaitCondition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-waitcondition.html)
- [`AWS::CloudFormation::WaitConditionHandle`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudformation-waitconditionhandle.html)

</details>

<details>
<summary><strong>AWS::CloudFront</strong> - 22 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudFront.html">halaman resmi service</a></summary>

- [`AWS::CloudFront::AnycastIpList`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-anycastiplist.html)
- [`AWS::CloudFront::CachePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-cachepolicy.html)
- [`AWS::CloudFront::CloudFrontOriginAccessIdentity`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-cloudfrontoriginaccessidentity.html)
- [`AWS::CloudFront::ConnectionFunction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-connectionfunction.html)
- [`AWS::CloudFront::ConnectionGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-connectiongroup.html)
- [`AWS::CloudFront::ContinuousDeploymentPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-continuousdeploymentpolicy.html)
- [`AWS::CloudFront::Distribution`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-distribution.html)
- [`AWS::CloudFront::DistributionTenant`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-distributiontenant.html)
- [`AWS::CloudFront::FieldLevelEncryptionConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-fieldlevelencryptionconfig.html)
- [`AWS::CloudFront::FieldLevelEncryptionProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-fieldlevelencryptionprofile.html)
- [`AWS::CloudFront::Function`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-function.html)
- [`AWS::CloudFront::KeyGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-keygroup.html)
- [`AWS::CloudFront::KeyValueStore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-keyvaluestore.html)
- [`AWS::CloudFront::MonitoringSubscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-monitoringsubscription.html)
- [`AWS::CloudFront::OriginAccessControl`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-originaccesscontrol.html)
- [`AWS::CloudFront::OriginRequestPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-originrequestpolicy.html)
- [`AWS::CloudFront::PublicKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-publickey.html)
- [`AWS::CloudFront::RealtimeLogConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-realtimelogconfig.html)
- [`AWS::CloudFront::ResponseHeadersPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-responseheaderspolicy.html)
- [`AWS::CloudFront::StreamingDistribution`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-streamingdistribution.html)
- [`AWS::CloudFront::TrustStore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-truststore.html)
- [`AWS::CloudFront::VpcOrigin`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudfront-vpcorigin.html)

</details>

<details>
<summary><strong>AWS::CloudHSM</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudHSM.html">halaman resmi service</a></summary>

- [`AWS::CloudHSM::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudhsm-cluster.html)

</details>

<details>
<summary><strong>AWS::CloudTrail</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudTrail.html">halaman resmi service</a></summary>

- [`AWS::CloudTrail::Channel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudtrail-channel.html)
- [`AWS::CloudTrail::Dashboard`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudtrail-dashboard.html)
- [`AWS::CloudTrail::EventDataStore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudtrail-eventdatastore.html)
- [`AWS::CloudTrail::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudtrail-resourcepolicy.html)
- [`AWS::CloudTrail::Trail`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudtrail-trail.html)

</details>

<details>
<summary><strong>AWS::CloudWatch</strong> - 22 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CloudWatch.html">halaman resmi service</a></summary>

- [`AWS::CloudWatch::AccessGrant`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-accessgrant.html)
- [`AWS::CloudWatch::AccessProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-accessprofile.html)
- [`AWS::CloudWatch::Alarm`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-alarm.html)
- [`AWS::CloudWatch::AlarmMuteRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-alarmmuterule.html)
- [`AWS::CloudWatch::Alert`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-alert.html)
- [`AWS::CloudWatch::AnomalyDetector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-anomalydetector.html)
- [`AWS::CloudWatch::CompositeAlarm`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-compositealarm.html)
- [`AWS::CloudWatch::Dashboard`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-dashboard.html)
- [`AWS::CloudWatch::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-domain.html)
- [`AWS::CloudWatch::DomainAccessGrantForOrganization`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-domainaccessgrantfororganization.html)
- [`AWS::CloudWatch::DomainForOrganization`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-domainfororganization.html)
- [`AWS::CloudWatch::Experiment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-experiment.html)
- [`AWS::CloudWatch::InsightRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-insightrule.html)
- [`AWS::CloudWatch::Integration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-integration.html)
- [`AWS::CloudWatch::LogAlarm`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-logalarm.html)
- [`AWS::CloudWatch::MetricDataQueryDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-metricdataquerydefinition.html)
- [`AWS::CloudWatch::MetricStream`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-metricstream.html)
- [`AWS::CloudWatch::OTelEnrichment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-otelenrichment.html)
- [`AWS::CloudWatch::OmniDashboard`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-omnidashboard.html)
- [`AWS::CloudWatch::ResourceMetricsConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-resourcemetricsconfiguration.html)
- [`AWS::CloudWatch::Space`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-space.html)
- [`AWS::CloudWatch::View`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-view.html)

</details>

<details>
<summary><strong>AWS::CodeArtifact</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeArtifact.html">halaman resmi service</a></summary>

- [`AWS::CodeArtifact::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codeartifact-domain.html)
- [`AWS::CodeArtifact::PackageGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codeartifact-packagegroup.html)
- [`AWS::CodeArtifact::Repository`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codeartifact-repository.html)

</details>

<details>
<summary><strong>AWS::CodeBuild</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeBuild.html">halaman resmi service</a></summary>

- [`AWS::CodeBuild::Fleet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codebuild-fleet.html)
- [`AWS::CodeBuild::Project`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codebuild-project.html)
- [`AWS::CodeBuild::ReportGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codebuild-reportgroup.html)
- [`AWS::CodeBuild::SourceCredential`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codebuild-sourcecredential.html)

</details>

<details>
<summary><strong>AWS::CodeCommit</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeCommit.html">halaman resmi service</a></summary>

- [`AWS::CodeCommit::Repository`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codecommit-repository.html)

</details>

<details>
<summary><strong>AWS::CodeConnections</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeConnections.html">halaman resmi service</a></summary>

- [`AWS::CodeConnections::Connection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codeconnections-connection.html)
- [`AWS::CodeConnections::Host`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codeconnections-host.html)

</details>

<details>
<summary><strong>AWS::CodeDeploy</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeDeploy.html">halaman resmi service</a></summary>

- [`AWS::CodeDeploy::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codedeploy-application.html)
- [`AWS::CodeDeploy::DeploymentConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codedeploy-deploymentconfig.html)
- [`AWS::CodeDeploy::DeploymentGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codedeploy-deploymentgroup.html)

</details>

<details>
<summary><strong>AWS::CodeGuruProfiler</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeGuruProfiler.html">halaman resmi service</a></summary>

- [`AWS::CodeGuruProfiler::ProfilingGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codeguruprofiler-profilinggroup.html)

</details>

<details>
<summary><strong>AWS::CodeGuruReviewer</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeGuruReviewer.html">halaman resmi service</a></summary>

- [`AWS::CodeGuruReviewer::RepositoryAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codegurureviewer-repositoryassociation.html)

</details>

<details>
<summary><strong>AWS::CodePipeline</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodePipeline.html">halaman resmi service</a></summary>

- [`AWS::CodePipeline::CustomActionType`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codepipeline-customactiontype.html)
- [`AWS::CodePipeline::Pipeline`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codepipeline-pipeline.html)
- [`AWS::CodePipeline::Webhook`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codepipeline-webhook.html)

</details>

<details>
<summary><strong>AWS::CodeStar</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeStar.html">halaman resmi service</a></summary>

- [`AWS::CodeStar::GitHubRepository`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codestar-githubrepository.html)

</details>

<details>
<summary><strong>AWS::CodeStarConnections</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeStarConnections.html">halaman resmi service</a></summary>

- [`AWS::CodeStarConnections::Connection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codestarconnections-connection.html)
- [`AWS::CodeStarConnections::RepositoryLink`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codestarconnections-repositorylink.html)
- [`AWS::CodeStarConnections::SyncConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codestarconnections-syncconfiguration.html)

</details>

<details>
<summary><strong>AWS::CodeStarNotifications</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CodeStarNotifications.html">halaman resmi service</a></summary>

- [`AWS::CodeStarNotifications::NotificationRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-codestarnotifications-notificationrule.html)

</details>

<details>
<summary><strong>AWS::Cognito</strong> - 21 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Cognito.html">halaman resmi service</a></summary>

- [`AWS::Cognito::CIMDPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-cimdpolicy.html)
- [`AWS::Cognito::IdentityPool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-identitypool.html)
- [`AWS::Cognito::IdentityPoolPrincipalTag`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-identitypoolprincipaltag.html)
- [`AWS::Cognito::IdentityPoolRoleAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-identitypoolroleattachment.html)
- [`AWS::Cognito::LogDeliveryConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-logdeliveryconfiguration.html)
- [`AWS::Cognito::ManagedLoginBranding`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-managedloginbranding.html)
- [`AWS::Cognito::Terms`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-terms.html)
- [`AWS::Cognito::UserPool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpool.html)
- [`AWS::Cognito::UserPoolClient`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpoolclient.html)
- [`AWS::Cognito::UserPoolClientSessionConfigurationAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpoolclientsessionconfigurationattachment.html)
- [`AWS::Cognito::UserPoolDomain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpooldomain.html)
- [`AWS::Cognito::UserPoolGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpoolgroup.html)
- [`AWS::Cognito::UserPoolIdentityProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpoolidentityprovider.html)
- [`AWS::Cognito::UserPoolRegionalConfigurationAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpoolregionalconfigurationattachment.html)
- [`AWS::Cognito::UserPoolReplica`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpoolreplica.html)
- [`AWS::Cognito::UserPoolResourceServer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpoolresourceserver.html)
- [`AWS::Cognito::UserPoolRiskConfigurationAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpoolriskconfigurationattachment.html)
- [`AWS::Cognito::UserPoolSessionConfigurationAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpoolsessionconfigurationattachment.html)
- [`AWS::Cognito::UserPoolUICustomizationAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpooluicustomizationattachment.html)
- [`AWS::Cognito::UserPoolUser`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpooluser.html)
- [`AWS::Cognito::UserPoolUserToGroupAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cognito-userpoolusertogroupattachment.html)

</details>

<details>
<summary><strong>AWS::Comprehend</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Comprehend.html">halaman resmi service</a></summary>

- [`AWS::Comprehend::DocumentClassifier`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-comprehend-documentclassifier.html)
- [`AWS::Comprehend::DocumentClassifierEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-comprehend-documentclassifierendpoint.html)
- [`AWS::Comprehend::EntityRecognizer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-comprehend-entityrecognizer.html)
- [`AWS::Comprehend::EntityRecognizerEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-comprehend-entityrecognizerendpoint.html)
- [`AWS::Comprehend::Flywheel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-comprehend-flywheel.html)

</details>

<details>
<summary><strong>AWS::ComputeOptimizer</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ComputeOptimizer.html">halaman resmi service</a></summary>

- [`AWS::ComputeOptimizer::AutomationRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-computeoptimizer-automationrule.html)

</details>

<details>
<summary><strong>AWS::Config</strong> - 11 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Config.html">halaman resmi service</a></summary>

- [`AWS::Config::AggregationAuthorization`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-config-aggregationauthorization.html)
- [`AWS::Config::ConfigRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-config-configrule.html)
- [`AWS::Config::ConfigurationAggregator`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-config-configurationaggregator.html)
- [`AWS::Config::ConfigurationRecorder`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-config-configurationrecorder.html)
- [`AWS::Config::ConformancePack`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-config-conformancepack.html)
- [`AWS::Config::Connector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-config-connector.html)
- [`AWS::Config::DeliveryChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-config-deliverychannel.html)
- [`AWS::Config::OrganizationConfigRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-config-organizationconfigrule.html)
- [`AWS::Config::OrganizationConformancePack`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-config-organizationconformancepack.html)
- [`AWS::Config::RemediationConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-config-remediationconfiguration.html)
- [`AWS::Config::StoredQuery`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-config-storedquery.html)

</details>

<details>
<summary><strong>AWS::Connect</strong> - 39 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Connect.html">halaman resmi service</a></summary>

- [`AWS::Connect::AgentStatus`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-agentstatus.html)
- [`AWS::Connect::ApprovedOrigin`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-approvedorigin.html)
- [`AWS::Connect::ContactFlow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-contactflow.html)
- [`AWS::Connect::ContactFlowModule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-contactflowmodule.html)
- [`AWS::Connect::ContactFlowModuleAlias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-contactflowmodulealias.html)
- [`AWS::Connect::ContactFlowModuleVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-contactflowmoduleversion.html)
- [`AWS::Connect::ContactFlowVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-contactflowversion.html)
- [`AWS::Connect::DataLakeAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-datalakeassociation.html)
- [`AWS::Connect::DataTable`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-datatable.html)
- [`AWS::Connect::DataTableAttribute`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-datatableattribute.html)
- [`AWS::Connect::DataTableRecord`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-datatablerecord.html)
- [`AWS::Connect::EmailAddress`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-emailaddress.html)
- [`AWS::Connect::EvaluationForm`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-evaluationform.html)
- [`AWS::Connect::HoursOfOperation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-hoursofoperation.html)
- [`AWS::Connect::Instance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-instance.html)
- [`AWS::Connect::InstanceStorageConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-instancestorageconfig.html)
- [`AWS::Connect::IntegrationAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-integrationassociation.html)
- [`AWS::Connect::Metric`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-metric.html)
- [`AWS::Connect::Notification`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-notification.html)
- [`AWS::Connect::PhoneNumber`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-phonenumber.html)
- [`AWS::Connect::PredefinedAttribute`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-predefinedattribute.html)
- [`AWS::Connect::Prompt`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-prompt.html)
- [`AWS::Connect::Queue`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-queue.html)
- [`AWS::Connect::QuickConnect`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-quickconnect.html)
- [`AWS::Connect::RoutingProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-routingprofile.html)
- [`AWS::Connect::Rule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-rule.html)
- [`AWS::Connect::SecurityKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-securitykey.html)
- [`AWS::Connect::SecurityProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-securityprofile.html)
- [`AWS::Connect::TaskTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-tasktemplate.html)
- [`AWS::Connect::TestCase`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-testcase.html)
- [`AWS::Connect::TrafficDistributionGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-trafficdistributiongroup.html)
- [`AWS::Connect::UseCase`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-usecase.html)
- [`AWS::Connect::User`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-user.html)
- [`AWS::Connect::UserHierarchyGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-userhierarchygroup.html)
- [`AWS::Connect::UserHierarchyStructure`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-userhierarchystructure.html)
- [`AWS::Connect::View`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-view.html)
- [`AWS::Connect::ViewVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-viewversion.html)
- [`AWS::Connect::Vocabulary`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-vocabulary.html)
- [`AWS::Connect::Workspace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connect-workspace.html)

</details>

<details>
<summary><strong>AWS::ConnectCampaigns</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ConnectCampaigns.html">halaman resmi service</a></summary>

- [`AWS::ConnectCampaigns::Campaign`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connectcampaigns-campaign.html)

</details>

<details>
<summary><strong>AWS::ConnectCampaignsV2</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ConnectCampaignsV2.html">halaman resmi service</a></summary>

- [`AWS::ConnectCampaignsV2::Campaign`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connectcampaignsv2-campaign.html)
- [`AWS::ConnectCampaignsV2::InstanceIntegration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connectcampaignsv2-instanceintegration.html)
- [`AWS::ConnectCampaignsV2::InstanceOnboarding`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-connectcampaignsv2-instanceonboarding.html)

</details>

<details>
<summary><strong>AWS::ControlTower</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ControlTower.html">halaman resmi service</a></summary>

- [`AWS::ControlTower::EnabledBaseline`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-controltower-enabledbaseline.html)
- [`AWS::ControlTower::EnabledControl`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-controltower-enabledcontrol.html)
- [`AWS::ControlTower::LandingZone`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-controltower-landingzone.html)

</details>

<details>
<summary><strong>AWS::CredentialBroker</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CredentialBroker.html">halaman resmi service</a></summary>

- [`AWS::CredentialBroker::CredentialProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-credentialbroker-credentialprovider.html)
- [`AWS::CredentialBroker::CredentialProviderPool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-credentialbroker-credentialproviderpool.html)

</details>

<details>
<summary><strong>AWS::CUR</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CUR.html">halaman resmi service</a></summary>

- [`AWS::CUR::ReportDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cur-reportdefinition.html)

</details>

<details>
<summary><strong>AWS::CustomerProfiles</strong> - 12 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_CustomerProfiles.html">halaman resmi service</a></summary>

- [`AWS::CustomerProfiles::CalculatedAttributeDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-calculatedattributedefinition.html)
- [`AWS::CustomerProfiles::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-domain.html)
- [`AWS::CustomerProfiles::DomainObjectType`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-domainobjecttype.html)
- [`AWS::CustomerProfiles::EventStream`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-eventstream.html)
- [`AWS::CustomerProfiles::EventTrigger`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-eventtrigger.html)
- [`AWS::CustomerProfiles::Integration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-integration.html)
- [`AWS::CustomerProfiles::IntentDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-intentdefinition.html)
- [`AWS::CustomerProfiles::ObjectType`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-objecttype.html)
- [`AWS::CustomerProfiles::Recommender`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-recommender.html)
- [`AWS::CustomerProfiles::RecommenderFilter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-recommenderfilter.html)
- [`AWS::CustomerProfiles::RecommenderSchema`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-recommenderschema.html)
- [`AWS::CustomerProfiles::SegmentDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-customerprofiles-segmentdefinition.html)

</details>

<details>
<summary><strong>AWS::DataBrew</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DataBrew.html">halaman resmi service</a></summary>

- [`AWS::DataBrew::Dataset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-databrew-dataset.html)
- [`AWS::DataBrew::Job`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-databrew-job.html)
- [`AWS::DataBrew::Project`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-databrew-project.html)
- [`AWS::DataBrew::Recipe`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-databrew-recipe.html)
- [`AWS::DataBrew::Ruleset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-databrew-ruleset.html)
- [`AWS::DataBrew::Schedule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-databrew-schedule.html)

</details>

<details>
<summary><strong>AWS::DataExchange</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DataExchange.html">halaman resmi service</a></summary>

- [`AWS::DataExchange::DataSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dataexchange-dataset.html)
- [`AWS::DataExchange::EventAction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dataexchange-eventaction.html)

</details>

<details>
<summary><strong>AWS::DataPipeline</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DataPipeline.html">halaman resmi service</a></summary>

- [`AWS::DataPipeline::Pipeline`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datapipeline-pipeline.html)

</details>

<details>
<summary><strong>AWS::DataSync</strong> - 13 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DataSync.html">halaman resmi service</a></summary>

- [`AWS::DataSync::Agent`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-agent.html)
- [`AWS::DataSync::LocationAzureBlob`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-locationazureblob.html)
- [`AWS::DataSync::LocationEFS`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-locationefs.html)
- [`AWS::DataSync::LocationFSxLustre`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-locationfsxlustre.html)
- [`AWS::DataSync::LocationFSxONTAP`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-locationfsxontap.html)
- [`AWS::DataSync::LocationFSxOpenZFS`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-locationfsxopenzfs.html)
- [`AWS::DataSync::LocationFSxWindows`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-locationfsxwindows.html)
- [`AWS::DataSync::LocationHDFS`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-locationhdfs.html)
- [`AWS::DataSync::LocationNFS`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-locationnfs.html)
- [`AWS::DataSync::LocationObjectStorage`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-locationobjectstorage.html)
- [`AWS::DataSync::LocationS3`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-locations3.html)
- [`AWS::DataSync::LocationSMB`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-locationsmb.html)
- [`AWS::DataSync::Task`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datasync-task.html)

</details>

<details>
<summary><strong>AWS::DataZone</strong> - 17 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DataZone.html">halaman resmi service</a></summary>

- [`AWS::DataZone::Connection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-connection.html)
- [`AWS::DataZone::DataSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-datasource.html)
- [`AWS::DataZone::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-domain.html)
- [`AWS::DataZone::DomainUnit`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-domainunit.html)
- [`AWS::DataZone::Environment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-environment.html)
- [`AWS::DataZone::EnvironmentActions`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-environmentactions.html)
- [`AWS::DataZone::EnvironmentBlueprintConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-environmentblueprintconfiguration.html)
- [`AWS::DataZone::EnvironmentProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-environmentprofile.html)
- [`AWS::DataZone::FormType`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-formtype.html)
- [`AWS::DataZone::GroupProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-groupprofile.html)
- [`AWS::DataZone::Owner`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-owner.html)
- [`AWS::DataZone::PolicyGrant`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-policygrant.html)
- [`AWS::DataZone::Project`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-project.html)
- [`AWS::DataZone::ProjectMembership`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-projectmembership.html)
- [`AWS::DataZone::ProjectProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-projectprofile.html)
- [`AWS::DataZone::SubscriptionTarget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-subscriptiontarget.html)
- [`AWS::DataZone::UserProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-userprofile.html)

</details>

<details>
<summary><strong>AWS::DAX</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DAX.html">halaman resmi service</a></summary>

- [`AWS::DAX::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dax-cluster.html)
- [`AWS::DAX::ParameterGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dax-parametergroup.html)
- [`AWS::DAX::SubnetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dax-subnetgroup.html)

</details>

<details>
<summary><strong>AWS::Deadline</strong> - 13 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Deadline.html">halaman resmi service</a></summary>

- [`AWS::Deadline::Budget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-budget.html)
- [`AWS::Deadline::Farm`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-farm.html)
- [`AWS::Deadline::Fleet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-fleet.html)
- [`AWS::Deadline::LicenseEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-licenseendpoint.html)
- [`AWS::Deadline::Limit`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-limit.html)
- [`AWS::Deadline::MeteredProduct`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-meteredproduct.html)
- [`AWS::Deadline::Monitor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-monitor.html)
- [`AWS::Deadline::Queue`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-queue.html)
- [`AWS::Deadline::QueueEnvironment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-queueenvironment.html)
- [`AWS::Deadline::QueueFleetAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-queuefleetassociation.html)
- [`AWS::Deadline::QueueLimitAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-queuelimitassociation.html)
- [`AWS::Deadline::StorageProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-storageprofile.html)
- [`AWS::Deadline::Worker`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-deadline-worker.html)

</details>

<details>
<summary><strong>AWS::Detective</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Detective.html">halaman resmi service</a></summary>

- [`AWS::Detective::Graph`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-detective-graph.html)
- [`AWS::Detective::MemberInvitation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-detective-memberinvitation.html)
- [`AWS::Detective::OrganizationAdmin`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-detective-organizationadmin.html)

</details>

<details>
<summary><strong>AWS::DeviceFarm</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DeviceFarm.html">halaman resmi service</a></summary>

- [`AWS::DeviceFarm::DevicePool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devicefarm-devicepool.html)
- [`AWS::DeviceFarm::InstanceProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devicefarm-instanceprofile.html)
- [`AWS::DeviceFarm::NetworkProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devicefarm-networkprofile.html)
- [`AWS::DeviceFarm::Project`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devicefarm-project.html)
- [`AWS::DeviceFarm::TestGridProject`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devicefarm-testgridproject.html)
- [`AWS::DeviceFarm::Upload`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devicefarm-upload.html)
- [`AWS::DeviceFarm::VPCEConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devicefarm-vpceconfiguration.html)

</details>

<details>
<summary><strong>AWS::DevOpsAgent</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DevOpsAgent.html">halaman resmi service</a></summary>

- [`AWS::DevOpsAgent::AgentSpace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devopsagent-agentspace.html)
- [`AWS::DevOpsAgent::Asset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devopsagent-asset.html)
- [`AWS::DevOpsAgent::Association`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devopsagent-association.html)
- [`AWS::DevOpsAgent::PrivateConnection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devopsagent-privateconnection.html)
- [`AWS::DevOpsAgent::Service`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devopsagent-service.html)
- [`AWS::DevOpsAgent::Trigger`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devopsagent-trigger.html)

</details>

<details>
<summary><strong>AWS::DevOpsGuru</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DevOpsGuru.html">halaman resmi service</a></summary>

- [`AWS::DevOpsGuru::LogAnomalyDetectionIntegration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devopsguru-loganomalydetectionintegration.html)
- [`AWS::DevOpsGuru::NotificationChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devopsguru-notificationchannel.html)
- [`AWS::DevOpsGuru::ResourceCollection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-devopsguru-resourcecollection.html)

</details>

<details>
<summary><strong>AWS::DirectConnect</strong> - 8 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DirectConnect.html">halaman resmi service</a></summary>

- [`AWS::DirectConnect::Connection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-directconnect-connection.html)
- [`AWS::DirectConnect::DirectConnectGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-directconnect-directconnectgateway.html)
- [`AWS::DirectConnect::DirectConnectGatewayAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-directconnect-directconnectgatewayassociation.html)
- [`AWS::DirectConnect::Lag`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-directconnect-lag.html)
- [`AWS::DirectConnect::PrivateVirtualInterface`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-directconnect-privatevirtualinterface.html)
- [`AWS::DirectConnect::PublicVirtualInterface`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-directconnect-publicvirtualinterface.html)
- [`AWS::DirectConnect::ResiliencyGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-directconnect-resiliencygroup.html)
- [`AWS::DirectConnect::TransitVirtualInterface`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-directconnect-transitvirtualinterface.html)

</details>

<details>
<summary><strong>AWS::DirectoryService</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DirectoryService.html">halaman resmi service</a></summary>

- [`AWS::DirectoryService::MicrosoftAD`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-directoryservice-microsoftad.html)
- [`AWS::DirectoryService::SimpleAD`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-directoryservice-simplead.html)

</details>

<details>
<summary><strong>AWS::DLM</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DLM.html">halaman resmi service</a></summary>

- [`AWS::DLM::LifecyclePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dlm-lifecyclepolicy.html)

</details>

<details>
<summary><strong>AWS::DMS</strong> - 11 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DMS.html">halaman resmi service</a></summary>

- [`AWS::DMS::Certificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dms-certificate.html)
- [`AWS::DMS::DataMigration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dms-datamigration.html)
- [`AWS::DMS::DataProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dms-dataprovider.html)
- [`AWS::DMS::Endpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dms-endpoint.html)
- [`AWS::DMS::EventSubscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dms-eventsubscription.html)
- [`AWS::DMS::InstanceProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dms-instanceprofile.html)
- [`AWS::DMS::MigrationProject`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dms-migrationproject.html)
- [`AWS::DMS::ReplicationConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dms-replicationconfig.html)
- [`AWS::DMS::ReplicationInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dms-replicationinstance.html)
- [`AWS::DMS::ReplicationSubnetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dms-replicationsubnetgroup.html)
- [`AWS::DMS::ReplicationTask`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dms-replicationtask.html)

</details>

<details>
<summary><strong>AWS::DocDB</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DocDB.html">halaman resmi service</a></summary>

- [`AWS::DocDB::DBCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-docdb-dbcluster.html)
- [`AWS::DocDB::DBClusterParameterGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-docdb-dbclusterparametergroup.html)
- [`AWS::DocDB::DBInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-docdb-dbinstance.html)
- [`AWS::DocDB::DBSubnetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-docdb-dbsubnetgroup.html)
- [`AWS::DocDB::EventSubscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-docdb-eventsubscription.html)
- [`AWS::DocDB::GlobalCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-docdb-globalcluster.html)

</details>

<details>
<summary><strong>AWS::DocDBElastic</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DocDBElastic.html">halaman resmi service</a></summary>

- [`AWS::DocDBElastic::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-docdbelastic-cluster.html)
- [`AWS::DocDBElastic::ClusterSnapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-docdbelastic-clustersnapshot.html)

</details>

<details>
<summary><strong>AWS::DRS</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DRS.html">halaman resmi service</a></summary>

- [`AWS::DRS::LaunchConfigurationTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-drs-launchconfigurationtemplate.html)
- [`AWS::DRS::RecoveryPlan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-drs-recoveryplan.html)
- [`AWS::DRS::ReplicationConfigurationTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-drs-replicationconfigurationtemplate.html)
- [`AWS::DRS::SourceNetwork`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-drs-sourcenetwork.html)

</details>

<details>
<summary><strong>AWS::DSQL</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DSQL.html">halaman resmi service</a></summary>

- [`AWS::DSQL::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dsql-cluster.html)
- [`AWS::DSQL::Stream`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dsql-stream.html)

</details>

<details>
<summary><strong>AWS::DynamoDB</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_DynamoDB.html">halaman resmi service</a></summary>

- [`AWS::DynamoDB::GlobalTable`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dynamodb-globaltable.html)
- [`AWS::DynamoDB::Table`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dynamodb-table.html)

</details>

<details>
<summary><strong>AWS::EC2</strong> - 129 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EC2.html">halaman resmi service</a></summary>

- [`AWS::EC2::ApplicationStatusCheck`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-applicationstatuscheck.html)
- [`AWS::EC2::CapacityManagerDataExport`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-capacitymanagerdataexport.html)
- [`AWS::EC2::CapacityReservation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-capacityreservation.html)
- [`AWS::EC2::CapacityReservationFleet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-capacityreservationfleet.html)
- [`AWS::EC2::CarrierGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-carriergateway.html)
- [`AWS::EC2::ClientVpnAuthorizationRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-clientvpnauthorizationrule.html)
- [`AWS::EC2::ClientVpnEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-clientvpnendpoint.html)
- [`AWS::EC2::ClientVpnRoute`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-clientvpnroute.html)
- [`AWS::EC2::ClientVpnTargetNetworkAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-clientvpntargetnetworkassociation.html)
- [`AWS::EC2::CustomerGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-customergateway.html)
- [`AWS::EC2::DHCPOptions`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-dhcpoptions.html)
- [`AWS::EC2::EC2Fleet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ec2fleet.html)
- [`AWS::EC2::EIP`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-eip.html)
- [`AWS::EC2::EIPAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-eipassociation.html)
- [`AWS::EC2::EgressOnlyInternetGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-egressonlyinternetgateway.html)
- [`AWS::EC2::EnclaveCertificateIamRoleAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-enclavecertificateiamroleassociation.html)
- [`AWS::EC2::FcaPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-fcapolicy.html)
- [`AWS::EC2::FcaPolicyAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-fcapolicyassociation.html)
- [`AWS::EC2::FlowLog`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-flowlog.html)
- [`AWS::EC2::FpgaImage`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-fpgaimage.html)
- [`AWS::EC2::GatewayRouteTableAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-gatewayroutetableassociation.html)
- [`AWS::EC2::Host`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-host.html)
- [`AWS::EC2::IPAM`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipam.html)
- [`AWS::EC2::IPAMAllocation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipamallocation.html)
- [`AWS::EC2::IPAMPool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipampool.html)
- [`AWS::EC2::IPAMPoolCidr`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipampoolcidr.html)
- [`AWS::EC2::IPAMPrefixListResolver`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipamprefixlistresolver.html)
- [`AWS::EC2::IPAMPrefixListResolverTarget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipamprefixlistresolvertarget.html)
- [`AWS::EC2::IPAMResourceDiscovery`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipamresourcediscovery.html)
- [`AWS::EC2::IPAMResourceDiscoveryAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipamresourcediscoveryassociation.html)
- [`AWS::EC2::IPAMScope`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipamscope.html)
- [`AWS::EC2::IPv4Pool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipv4pool.html)
- [`AWS::EC2::Instance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-instance.html)
- [`AWS::EC2::InstanceConnectEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-instanceconnectendpoint.html)
- [`AWS::EC2::InstanceEventWindow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-instanceeventwindow.html)
- [`AWS::EC2::InternetGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-internetgateway.html)
- [`AWS::EC2::IpPoolRouteTableAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ippoolroutetableassociation.html)
- [`AWS::EC2::IpamExternalResourceVerificationToken`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipamexternalresourceverificationtoken.html)
- [`AWS::EC2::IpamInternetRegistryAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-ipaminternetregistryassociation.html)
- [`AWS::EC2::KeyPair`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-keypair.html)
- [`AWS::EC2::LaunchTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-launchtemplate.html)
- [`AWS::EC2::LocalGatewayRoute`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-localgatewayroute.html)
- [`AWS::EC2::LocalGatewayRouteTable`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-localgatewayroutetable.html)
- [`AWS::EC2::LocalGatewayRouteTableVPCAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-localgatewayroutetablevpcassociation.html)
- [`AWS::EC2::LocalGatewayRouteTableVirtualInterfaceGroupAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-localgatewayroutetablevirtualinterfacegroupassociation.html)
- [`AWS::EC2::LocalGatewayVirtualInterface`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-localgatewayvirtualinterface.html)
- [`AWS::EC2::LocalGatewayVirtualInterfaceGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-localgatewayvirtualinterfacegroup.html)
- [`AWS::EC2::NatGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-natgateway.html)
- [`AWS::EC2::NetworkAcl`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-networkacl.html)
- [`AWS::EC2::NetworkAclEntry`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-networkaclentry.html)
- [`AWS::EC2::NetworkInsightsAccessScope`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-networkinsightsaccessscope.html)
- [`AWS::EC2::NetworkInsightsAccessScopeAnalysis`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-networkinsightsaccessscopeanalysis.html)
- [`AWS::EC2::NetworkInsightsAnalysis`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-networkinsightsanalysis.html)
- [`AWS::EC2::NetworkInsightsPath`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-networkinsightspath.html)
- [`AWS::EC2::NetworkInterface`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-networkinterface.html)
- [`AWS::EC2::NetworkInterfaceAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-networkinterfaceattachment.html)
- [`AWS::EC2::NetworkInterfacePermission`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-networkinterfacepermission.html)
- [`AWS::EC2::NetworkPerformanceMetricSubscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-networkperformancemetricsubscription.html)
- [`AWS::EC2::PlacementGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-placementgroup.html)
- [`AWS::EC2::PrefixList`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-prefixlist.html)
- [`AWS::EC2::Route`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-route.html)
- [`AWS::EC2::RouteServer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-routeserver.html)
- [`AWS::EC2::RouteServerAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-routeserverassociation.html)
- [`AWS::EC2::RouteServerEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-routeserverendpoint.html)
- [`AWS::EC2::RouteServerPeer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-routeserverpeer.html)
- [`AWS::EC2::RouteServerPropagation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-routeserverpropagation.html)
- [`AWS::EC2::RouteTable`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-routetable.html)
- [`AWS::EC2::SecondaryNetwork`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-secondarynetwork.html)
- [`AWS::EC2::SecurityGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-securitygroup.html)
- [`AWS::EC2::SecurityGroupEgress`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-securitygroupegress.html)
- [`AWS::EC2::SecurityGroupIngress`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-securitygroupingress.html)
- [`AWS::EC2::SecurityGroupVpcAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-securitygroupvpcassociation.html)
- [`AWS::EC2::Snapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-snapshot.html)
- [`AWS::EC2::SnapshotBlockPublicAccess`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-snapshotblockpublicaccess.html)
- [`AWS::EC2::SpotFleet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-spotfleet.html)
- [`AWS::EC2::SqlHaStandbyDetectedInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-sqlhastandbydetectedinstance.html)
- [`AWS::EC2::Subnet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-subnet.html)
- [`AWS::EC2::SubnetCidrBlock`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-subnetcidrblock.html)
- [`AWS::EC2::SubnetCidrReservation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-subnetcidrreservation.html)
- [`AWS::EC2::SubnetNetworkAclAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-subnetnetworkaclassociation.html)
- [`AWS::EC2::SubnetRouteTableAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-subnetroutetableassociation.html)
- [`AWS::EC2::TrafficMirrorFilter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-trafficmirrorfilter.html)
- [`AWS::EC2::TrafficMirrorFilterRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-trafficmirrorfilterrule.html)
- [`AWS::EC2::TrafficMirrorSession`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-trafficmirrorsession.html)
- [`AWS::EC2::TrafficMirrorTarget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-trafficmirrortarget.html)
- [`AWS::EC2::TransitGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgateway.html)
- [`AWS::EC2::TransitGatewayAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewayattachment.html)
- [`AWS::EC2::TransitGatewayAttachmentNatConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewayattachmentnatconfiguration.html)
- [`AWS::EC2::TransitGatewayConnect`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewayconnect.html)
- [`AWS::EC2::TransitGatewayConnectPeer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewayconnectpeer.html)
- [`AWS::EC2::TransitGatewayMeteringPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewaymeteringpolicy.html)
- [`AWS::EC2::TransitGatewayMeteringPolicyEntry`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewaymeteringpolicyentry.html)
- [`AWS::EC2::TransitGatewayMulticastDomain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewaymulticastdomain.html)
- [`AWS::EC2::TransitGatewayMulticastDomainAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewaymulticastdomainassociation.html)
- [`AWS::EC2::TransitGatewayMulticastGroupMember`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewaymulticastgroupmember.html)
- [`AWS::EC2::TransitGatewayMulticastGroupSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewaymulticastgroupsource.html)
- [`AWS::EC2::TransitGatewayNetworkFunctionAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewaynetworkfunctionattachment.html)
- [`AWS::EC2::TransitGatewayPeeringAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewaypeeringattachment.html)
- [`AWS::EC2::TransitGatewayPolicyTable`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewaypolicytable.html)
- [`AWS::EC2::TransitGatewayPolicyTableAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewaypolicytableassociation.html)
- [`AWS::EC2::TransitGatewayPolicyTableEntry`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewaypolicytableentry.html)
- [`AWS::EC2::TransitGatewayRoute`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewayroute.html)
- [`AWS::EC2::TransitGatewayRouteTable`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewayroutetable.html)
- [`AWS::EC2::TransitGatewayRouteTableAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewayroutetableassociation.html)
- [`AWS::EC2::TransitGatewayRouteTablePropagation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewayroutetablepropagation.html)
- [`AWS::EC2::TransitGatewayVpcAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-transitgatewayvpcattachment.html)
- [`AWS::EC2::VPC`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpc.html)
- [`AWS::EC2::VPCBlockPublicAccessExclusion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpcblockpublicaccessexclusion.html)
- [`AWS::EC2::VPCBlockPublicAccessOptions`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpcblockpublicaccessoptions.html)
- [`AWS::EC2::VPCCidrBlock`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpccidrblock.html)
- [`AWS::EC2::VPCDHCPOptionsAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpcdhcpoptionsassociation.html)
- [`AWS::EC2::VPCEncryptionControl`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpcencryptioncontrol.html)
- [`AWS::EC2::VPCEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpcendpoint.html)
- [`AWS::EC2::VPCEndpointConnectionNotification`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpcendpointconnectionnotification.html)
- [`AWS::EC2::VPCEndpointService`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpcendpointservice.html)
- [`AWS::EC2::VPCEndpointServicePermissions`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpcendpointservicepermissions.html)
- [`AWS::EC2::VPCGatewayAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpcgatewayattachment.html)
- [`AWS::EC2::VPCPeeringConnection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpcpeeringconnection.html)
- [`AWS::EC2::VPNConcentrator`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpnconcentrator.html)
- [`AWS::EC2::VPNConnection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpnconnection.html)
- [`AWS::EC2::VPNConnectionRoute`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpnconnectionroute.html)
- [`AWS::EC2::VPNGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpngateway.html)
- [`AWS::EC2::VPNGatewayRoutePropagation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-vpngatewayroutepropagation.html)
- [`AWS::EC2::VerifiedAccessEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-verifiedaccessendpoint.html)
- [`AWS::EC2::VerifiedAccessGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-verifiedaccessgroup.html)
- [`AWS::EC2::VerifiedAccessInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-verifiedaccessinstance.html)
- [`AWS::EC2::VerifiedAccessTrustProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-verifiedaccesstrustprovider.html)
- [`AWS::EC2::Volume`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-volume.html)
- [`AWS::EC2::VolumeAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ec2-volumeattachment.html)

</details>

<details>
<summary><strong>AWS::ECR</strong> - 10 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ECR.html">halaman resmi service</a></summary>

- [`AWS::ECR::PublicPremiumRepository`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecr-publicpremiumrepository.html)
- [`AWS::ECR::PublicRepository`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecr-publicrepository.html)
- [`AWS::ECR::PullThroughCacheRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecr-pullthroughcacherule.html)
- [`AWS::ECR::PullTimeUpdateExclusion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecr-pulltimeupdateexclusion.html)
- [`AWS::ECR::RegistryPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecr-registrypolicy.html)
- [`AWS::ECR::RegistryScanningConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecr-registryscanningconfiguration.html)
- [`AWS::ECR::ReplicationConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecr-replicationconfiguration.html)
- [`AWS::ECR::Repository`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecr-repository.html)
- [`AWS::ECR::RepositoryCreationTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecr-repositorycreationtemplate.html)
- [`AWS::ECR::SigningConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecr-signingconfiguration.html)

</details>

<details>
<summary><strong>AWS::ECS</strong> - 12 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ECS.html">halaman resmi service</a></summary>

- [`AWS::ECS::CapacityProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-capacityprovider.html)
- [`AWS::ECS::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-cluster.html)
- [`AWS::ECS::ClusterCapacityProviderAssociations`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-clustercapacityproviderassociations.html)
- [`AWS::ECS::Daemon`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-daemon.html)
- [`AWS::ECS::DaemonTaskDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-daemontaskdefinition.html)
- [`AWS::ECS::ExpressGatewayService`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-expressgatewayservice.html)
- [`AWS::ECS::Gateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-gateway.html)
- [`AWS::ECS::GatewayClusterAssociations`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-gatewayclusterassociations.html)
- [`AWS::ECS::PrimaryTaskSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-primarytaskset.html)
- [`AWS::ECS::Service`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-service.html)
- [`AWS::ECS::TaskDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-taskdefinition.html)
- [`AWS::ECS::TaskSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ecs-taskset.html)

</details>

<details>
<summary><strong>AWS::EFS</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EFS.html">halaman resmi service</a></summary>

- [`AWS::EFS::AccessPoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-efs-accesspoint.html)
- [`AWS::EFS::FileSystem`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-efs-filesystem.html)
- [`AWS::EFS::MountTarget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-efs-mounttarget.html)

</details>

<details>
<summary><strong>AWS::EKS</strong> - 9 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EKS.html">halaman resmi service</a></summary>

- [`AWS::EKS::AccessEntry`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eks-accessentry.html)
- [`AWS::EKS::Addon`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eks-addon.html)
- [`AWS::EKS::Capability`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eks-capability.html)
- [`AWS::EKS::CertificateAuthority`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eks-certificateauthority.html)
- [`AWS::EKS::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eks-cluster.html)
- [`AWS::EKS::FargateProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eks-fargateprofile.html)
- [`AWS::EKS::IdentityProviderConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eks-identityproviderconfig.html)
- [`AWS::EKS::Nodegroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eks-nodegroup.html)
- [`AWS::EKS::PodIdentityAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eks-podidentityassociation.html)

</details>

<details>
<summary><strong>AWS::ElastiCache</strong> - 12 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElastiCache.html">halaman resmi service</a></summary>

- [`AWS::ElastiCache::CacheCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-cachecluster.html)
- [`AWS::ElastiCache::GlobalReplicationGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-globalreplicationgroup.html)
- [`AWS::ElastiCache::ParameterGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-parametergroup.html)
- [`AWS::ElastiCache::ReplicationGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-replicationgroup.html)
- [`AWS::ElastiCache::SecurityGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-securitygroup.html)
- [`AWS::ElastiCache::SecurityGroupIngress`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-securitygroupingress.html)
- [`AWS::ElastiCache::ServerlessCache`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-serverlesscache.html)
- [`AWS::ElastiCache::ServerlessCacheSnapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-serverlesscachesnapshot.html)
- [`AWS::ElastiCache::Snapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-snapshot.html)
- [`AWS::ElastiCache::SubnetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-subnetgroup.html)
- [`AWS::ElastiCache::User`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-user.html)
- [`AWS::ElastiCache::UserGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticache-usergroup.html)

</details>

<details>
<summary><strong>AWS::ElasticBeanstalk</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElasticBeanstalk.html">halaman resmi service</a></summary>

- [`AWS::ElasticBeanstalk::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticbeanstalk-application.html)
- [`AWS::ElasticBeanstalk::ApplicationVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticbeanstalk-applicationversion.html)
- [`AWS::ElasticBeanstalk::ConfigurationTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticbeanstalk-configurationtemplate.html)
- [`AWS::ElasticBeanstalk::Environment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticbeanstalk-environment.html)

</details>

<details>
<summary><strong>AWS::ElasticLoadBalancing</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElasticLoadBalancing.html">halaman resmi service</a></summary>

- [`AWS::ElasticLoadBalancing::LoadBalancer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticloadbalancing-loadbalancer.html)

</details>

<details>
<summary><strong>AWS::ElasticLoadBalancingProxy</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElasticLoadBalancingProxy.html">halaman resmi service</a></summary>

- [`AWS::ElasticLoadBalancingProxy::CertificateAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticloadbalancingproxy-certificateassociation.html)
- [`AWS::ElasticLoadBalancingProxy::Proxy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticloadbalancingproxy-proxy.html)

</details>

<details>
<summary><strong>AWS::ElasticLoadBalancingV2</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElasticLoadBalancingV2.html">halaman resmi service</a></summary>

- [`AWS::ElasticLoadBalancingV2::Listener`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticloadbalancingv2-listener.html)
- [`AWS::ElasticLoadBalancingV2::ListenerCertificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticloadbalancingv2-listenercertificate.html)
- [`AWS::ElasticLoadBalancingV2::ListenerRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticloadbalancingv2-listenerrule.html)
- [`AWS::ElasticLoadBalancingV2::LoadBalancer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticloadbalancingv2-loadbalancer.html)
- [`AWS::ElasticLoadBalancingV2::TargetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticloadbalancingv2-targetgroup.html)
- [`AWS::ElasticLoadBalancingV2::TrustStore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticloadbalancingv2-truststore.html)
- [`AWS::ElasticLoadBalancingV2::TrustStoreRevocation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticloadbalancingv2-truststorerevocation.html)

</details>

<details>
<summary><strong>AWS::Elasticsearch</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Elasticsearch.html">halaman resmi service</a></summary>

- [`AWS::Elasticsearch::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elasticsearch-domain.html)

</details>

<details>
<summary><strong>AWS::ElementalInference</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ElementalInference.html">halaman resmi service</a></summary>

- [`AWS::ElementalInference::Dictionary`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elementalinference-dictionary.html)
- [`AWS::ElementalInference::Feed`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-elementalinference-feed.html)

</details>

<details>
<summary><strong>AWS::EMR</strong> - 8 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EMR.html">halaman resmi service</a></summary>

- [`AWS::EMR::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emr-cluster.html)
- [`AWS::EMR::InstanceFleetConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emr-instancefleetconfig.html)
- [`AWS::EMR::InstanceGroupConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emr-instancegroupconfig.html)
- [`AWS::EMR::SecurityConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emr-securityconfiguration.html)
- [`AWS::EMR::Step`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emr-step.html)
- [`AWS::EMR::Studio`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emr-studio.html)
- [`AWS::EMR::StudioSessionMapping`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emr-studiosessionmapping.html)
- [`AWS::EMR::WALWorkspace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emr-walworkspace.html)

</details>

<details>
<summary><strong>AWS::EMRContainers</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EMRContainers.html">halaman resmi service</a></summary>

- [`AWS::EMRContainers::Endpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emrcontainers-endpoint.html)
- [`AWS::EMRContainers::JobTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emrcontainers-jobtemplate.html)
- [`AWS::EMRContainers::SecurityConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emrcontainers-securityconfiguration.html)
- [`AWS::EMRContainers::VirtualCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emrcontainers-virtualcluster.html)

</details>

<details>
<summary><strong>AWS::EMRServerless</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EMRServerless.html">halaman resmi service</a></summary>

- [`AWS::EMRServerless::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-emrserverless-application.html)

</details>

<details>
<summary><strong>AWS::EntityResolution</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EntityResolution.html">halaman resmi service</a></summary>

- [`AWS::EntityResolution::IdMappingWorkflow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-entityresolution-idmappingworkflow.html)
- [`AWS::EntityResolution::IdNamespace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-entityresolution-idnamespace.html)
- [`AWS::EntityResolution::MatchingWorkflow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-entityresolution-matchingworkflow.html)
- [`AWS::EntityResolution::PolicyStatement`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-entityresolution-policystatement.html)
- [`AWS::EntityResolution::SchemaMapping`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-entityresolution-schemamapping.html)

</details>

<details>
<summary><strong>AWS::Events</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Events.html">halaman resmi service</a></summary>

- [`AWS::Events::ApiDestination`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-events-apidestination.html)
- [`AWS::Events::Archive`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-events-archive.html)
- [`AWS::Events::Connection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-events-connection.html)
- [`AWS::Events::Endpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-events-endpoint.html)
- [`AWS::Events::EventBus`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-events-eventbus.html)
- [`AWS::Events::EventBusPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-events-eventbuspolicy.html)
- [`AWS::Events::Rule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-events-rule.html)

</details>

<details>
<summary><strong>AWS::EventSchemas</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EventSchemas.html">halaman resmi service</a></summary>

- [`AWS::EventSchemas::Discoverer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eventschemas-discoverer.html)
- [`AWS::EventSchemas::Registry`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eventschemas-registry.html)
- [`AWS::EventSchemas::RegistryPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eventschemas-registrypolicy.html)
- [`AWS::EventSchemas::Schema`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eventschemas-schema.html)

</details>

<details>
<summary><strong>AWS::EventsV2</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EventsV2.html">halaman resmi service</a></summary>

- [`AWS::EventsV2::EventBus`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eventsv2-eventbus.html)
- [`AWS::EventsV2::EventSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eventsv2-eventsource.html)
- [`AWS::EventsV2::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eventsv2-resourcepolicy.html)
- [`AWS::EventsV2::Subscriber`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-eventsv2-subscriber.html)

</details>

<details>
<summary><strong>AWS::Evidently</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Evidently.html">halaman resmi service</a></summary>

- [`AWS::Evidently::Experiment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-evidently-experiment.html)
- [`AWS::Evidently::Feature`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-evidently-feature.html)
- [`AWS::Evidently::Launch`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-evidently-launch.html)
- [`AWS::Evidently::Project`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-evidently-project.html)
- [`AWS::Evidently::Segment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-evidently-segment.html)

</details>

<details>
<summary><strong>AWS::EVS</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_EVS.html">halaman resmi service</a></summary>

- [`AWS::EVS::Environment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-evs-environment.html)

</details>

<details>
<summary><strong>AWS::FinSpace</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_FinSpace.html">halaman resmi service</a></summary>

- [`AWS::FinSpace::Environment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-finspace-environment.html)

</details>

<details>
<summary><strong>AWS::FIS</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_FIS.html">halaman resmi service</a></summary>

- [`AWS::FIS::ExperimentTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fis-experimenttemplate.html)
- [`AWS::FIS::TargetAccountConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fis-targetaccountconfiguration.html)

</details>

<details>
<summary><strong>AWS::FMS</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_FMS.html">halaman resmi service</a></summary>

- [`AWS::FMS::ApplicationsList`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fms-applicationslist.html)
- [`AWS::FMS::NotificationChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fms-notificationchannel.html)
- [`AWS::FMS::Policy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fms-policy.html)
- [`AWS::FMS::ProtocolsList`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fms-protocolslist.html)
- [`AWS::FMS::ResourceSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fms-resourceset.html)

</details>

<details>
<summary><strong>AWS::Forecast</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Forecast.html">halaman resmi service</a></summary>

- [`AWS::Forecast::Dataset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-forecast-dataset.html)
- [`AWS::Forecast::DatasetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-forecast-datasetgroup.html)

</details>

<details>
<summary><strong>AWS::FraudDetector</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_FraudDetector.html">halaman resmi service</a></summary>

- [`AWS::FraudDetector::Detector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-frauddetector-detector.html)
- [`AWS::FraudDetector::EntityType`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-frauddetector-entitytype.html)
- [`AWS::FraudDetector::EventType`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-frauddetector-eventtype.html)
- [`AWS::FraudDetector::Label`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-frauddetector-label.html)
- [`AWS::FraudDetector::List`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-frauddetector-list.html)
- [`AWS::FraudDetector::Outcome`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-frauddetector-outcome.html)
- [`AWS::FraudDetector::Variable`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-frauddetector-variable.html)

</details>

<details>
<summary><strong>AWS::FSx</strong> - 13 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_FSx.html">halaman resmi service</a></summary>

- [`AWS::FSx::Backup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-backup.html)
- [`AWS::FSx::ClusterPeer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-clusterpeer.html)
- [`AWS::FSx::DataRepositoryAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-datarepositoryassociation.html)
- [`AWS::FSx::FileCache`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-filecache.html)
- [`AWS::FSx::FileSystem`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-filesystem.html)
- [`AWS::FSx::S3AccessPointAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-s3accesspointattachment.html)
- [`AWS::FSx::SnapmirrorPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-snapmirrorpolicy.html)
- [`AWS::FSx::SnapmirrorRelationship`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-snapmirrorrelationship.html)
- [`AWS::FSx::Snapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-snapshot.html)
- [`AWS::FSx::SnapshotPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-snapshotpolicy.html)
- [`AWS::FSx::StorageVirtualMachine`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-storagevirtualmachine.html)
- [`AWS::FSx::StorageVirtualMachinePeer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-storagevirtualmachinepeer.html)
- [`AWS::FSx::Volume`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-fsx-volume.html)

</details>

<details>
<summary><strong>AWS::GameLift</strong> - 11 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GameLift.html">halaman resmi service</a></summary>

- [`AWS::GameLift::Alias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-alias.html)
- [`AWS::GameLift::Build`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-build.html)
- [`AWS::GameLift::ContainerFleet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-containerfleet.html)
- [`AWS::GameLift::ContainerGroupDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-containergroupdefinition.html)
- [`AWS::GameLift::Fleet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-fleet.html)
- [`AWS::GameLift::GameServerGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-gameservergroup.html)
- [`AWS::GameLift::GameSessionQueue`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-gamesessionqueue.html)
- [`AWS::GameLift::Location`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-location.html)
- [`AWS::GameLift::MatchmakingConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-matchmakingconfiguration.html)
- [`AWS::GameLift::MatchmakingRuleSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-matchmakingruleset.html)
- [`AWS::GameLift::Script`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-script.html)

</details>

<details>
<summary><strong>AWS::GameLiftStreams</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GameLiftStreams.html">halaman resmi service</a></summary>

- [`AWS::GameLiftStreams::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gameliftstreams-application.html)
- [`AWS::GameLiftStreams::StreamGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gameliftstreams-streamgroup.html)

</details>

<details>
<summary><strong>AWS::GammaDilithium</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GammaDilithium.html">halaman resmi service</a></summary>

- [`AWS::GammaDilithium::JobDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gammadilithium-jobdefinition.html)

</details>

<details>
<summary><strong>AWS::GlobalAccelerator</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GlobalAccelerator.html">halaman resmi service</a></summary>

- [`AWS::GlobalAccelerator::Accelerator`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-globalaccelerator-accelerator.html)
- [`AWS::GlobalAccelerator::CrossAccountAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-globalaccelerator-crossaccountattachment.html)
- [`AWS::GlobalAccelerator::EndpointGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-globalaccelerator-endpointgroup.html)
- [`AWS::GlobalAccelerator::Listener`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-globalaccelerator-listener.html)

</details>

<details>
<summary><strong>AWS::Glue</strong> - 29 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Glue.html">halaman resmi service</a></summary>

- [`AWS::Glue::Blueprint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-blueprint.html)
- [`AWS::Glue::Catalog`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-catalog.html)
- [`AWS::Glue::Classifier`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-classifier.html)
- [`AWS::Glue::Connection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-connection.html)
- [`AWS::Glue::ConnectionType`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-connectiontype.html)
- [`AWS::Glue::Crawler`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-crawler.html)
- [`AWS::Glue::CustomEntityType`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-customentitytype.html)
- [`AWS::Glue::DataCatalogEncryptionSettings`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-datacatalogencryptionsettings.html)
- [`AWS::Glue::DataQualityRuleset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-dataqualityruleset.html)
- [`AWS::Glue::Database`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-database.html)
- [`AWS::Glue::DevEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-devendpoint.html)
- [`AWS::Glue::IdentityCenterConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-identitycenterconfiguration.html)
- [`AWS::Glue::Integration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-integration.html)
- [`AWS::Glue::IntegrationResourceProperty`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-integrationresourceproperty.html)
- [`AWS::Glue::Job`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-job.html)
- [`AWS::Glue::MLTransform`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-mltransform.html)
- [`AWS::Glue::Partition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-partition.html)
- [`AWS::Glue::Registry`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-registry.html)
- [`AWS::Glue::Schema`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-schema.html)
- [`AWS::Glue::SchemaVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-schemaversion.html)
- [`AWS::Glue::SchemaVersionMetadata`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-schemaversionmetadata.html)
- [`AWS::Glue::SecurityConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-securityconfiguration.html)
- [`AWS::Glue::Session`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-session.html)
- [`AWS::Glue::Table`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-table.html)
- [`AWS::Glue::TableOptimizer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-tableoptimizer.html)
- [`AWS::Glue::Trigger`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-trigger.html)
- [`AWS::Glue::UsageProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-usageprofile.html)
- [`AWS::Glue::UserDefinedFunction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-userdefinedfunction.html)
- [`AWS::Glue::Workflow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-glue-workflow.html)

</details>

<details>
<summary><strong>AWS::Grafana</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Grafana.html">halaman resmi service</a></summary>

- [`AWS::Grafana::Workspace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-grafana-workspace.html)

</details>

<details>
<summary><strong>AWS::Greengrass</strong> - 16 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Greengrass.html">halaman resmi service</a></summary>

- [`AWS::Greengrass::ConnectorDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-connectordefinition.html)
- [`AWS::Greengrass::ConnectorDefinitionVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-connectordefinitionversion.html)
- [`AWS::Greengrass::CoreDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-coredefinition.html)
- [`AWS::Greengrass::CoreDefinitionVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-coredefinitionversion.html)
- [`AWS::Greengrass::DeviceDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-devicedefinition.html)
- [`AWS::Greengrass::DeviceDefinitionVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-devicedefinitionversion.html)
- [`AWS::Greengrass::FunctionDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-functiondefinition.html)
- [`AWS::Greengrass::FunctionDefinitionVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-functiondefinitionversion.html)
- [`AWS::Greengrass::Group`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-group.html)
- [`AWS::Greengrass::GroupVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-groupversion.html)
- [`AWS::Greengrass::LoggerDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-loggerdefinition.html)
- [`AWS::Greengrass::LoggerDefinitionVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-loggerdefinitionversion.html)
- [`AWS::Greengrass::ResourceDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-resourcedefinition.html)
- [`AWS::Greengrass::ResourceDefinitionVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-resourcedefinitionversion.html)
- [`AWS::Greengrass::SubscriptionDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-subscriptiondefinition.html)
- [`AWS::Greengrass::SubscriptionDefinitionVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrass-subscriptiondefinitionversion.html)

</details>

<details>
<summary><strong>AWS::GreengrassV2</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GreengrassV2.html">halaman resmi service</a></summary>

- [`AWS::GreengrassV2::ComponentVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrassv2-componentversion.html)
- [`AWS::GreengrassV2::Deployment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrassv2-deployment.html)

</details>

<details>
<summary><strong>AWS::GroundStation</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GroundStation.html">halaman resmi service</a></summary>

- [`AWS::GroundStation::Config`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-groundstation-config.html)
- [`AWS::GroundStation::DataflowEndpointGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-groundstation-dataflowendpointgroup.html)
- [`AWS::GroundStation::DataflowEndpointGroupV2`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-groundstation-dataflowendpointgroupv2.html)
- [`AWS::GroundStation::MissionProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-groundstation-missionprofile.html)

</details>

<details>
<summary><strong>AWS::GuardDuty</strong> - 11 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_GuardDuty.html">halaman resmi service</a></summary>

- [`AWS::GuardDuty::CustomDetectionRuleAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-guardduty-customdetectionruleassociation.html)
- [`AWS::GuardDuty::Detector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-guardduty-detector.html)
- [`AWS::GuardDuty::Filter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-guardduty-filter.html)
- [`AWS::GuardDuty::IPSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-guardduty-ipset.html)
- [`AWS::GuardDuty::MalwareProtectionPlan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-guardduty-malwareprotectionplan.html)
- [`AWS::GuardDuty::Master`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-guardduty-master.html)
- [`AWS::GuardDuty::Member`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-guardduty-member.html)
- [`AWS::GuardDuty::PublishingDestination`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-guardduty-publishingdestination.html)
- [`AWS::GuardDuty::ThreatEntitySet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-guardduty-threatentityset.html)
- [`AWS::GuardDuty::ThreatIntelSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-guardduty-threatintelset.html)
- [`AWS::GuardDuty::TrustedEntitySet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-guardduty-trustedentityset.html)

</details>

<details>
<summary><strong>AWS::HealthAgent</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_HealthAgent.html">halaman resmi service</a></summary>

- [`AWS::HealthAgent::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-healthagent-domain.html)

</details>

<details>
<summary><strong>AWS::HealthImaging</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_HealthImaging.html">halaman resmi service</a></summary>

- [`AWS::HealthImaging::Datastore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-healthimaging-datastore.html)

</details>

<details>
<summary><strong>AWS::HealthLake</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_HealthLake.html">halaman resmi service</a></summary>

- [`AWS::HealthLake::DataTransformationProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-healthlake-datatransformationprofile.html)
- [`AWS::HealthLake::FHIRDatastore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-healthlake-fhirdatastore.html)

</details>

<details>
<summary><strong>AWS::IAM</strong> - 18 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IAM.html">halaman resmi service</a></summary>

- [`AWS::IAM::AccessKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-accesskey.html)
- [`AWS::IAM::Group`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-group.html)
- [`AWS::IAM::GroupPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-grouppolicy.html)
- [`AWS::IAM::InstanceProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-instanceprofile.html)
- [`AWS::IAM::ManagedPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-managedpolicy.html)
- [`AWS::IAM::OIDCProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-oidcprovider.html)
- [`AWS::IAM::Policy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-policy.html)
- [`AWS::IAM::Role`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-role.html)
- [`AWS::IAM::RolePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-rolepolicy.html)
- [`AWS::IAM::SAMLProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-samlprovider.html)
- [`AWS::IAM::ServerCertificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-servercertificate.html)
- [`AWS::IAM::ServiceLinkedRole`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-servicelinkedrole.html)
- [`AWS::IAM::User`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-user.html)
- [`AWS::IAM::UserPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-userpolicy.html)
- [`AWS::IAM::UserToGroupAddition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-usertogroupaddition.html)
- [`AWS::IAM::VirtualMFADevice`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-virtualmfadevice.html)
- [`AWS::IAM::WorkloadIdentityProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-workloadidentityprovider.html)
- [`AWS::IAM::WorkloadIdentityTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-workloadidentitytemplate.html)

</details>

<details>
<summary><strong>AWS::IdentityStore</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IdentityStore.html">halaman resmi service</a></summary>

- [`AWS::IdentityStore::Group`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-identitystore-group.html)
- [`AWS::IdentityStore::GroupMembership`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-identitystore-groupmembership.html)
- [`AWS::IdentityStore::User`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-identitystore-user.html)

</details>

<details>
<summary><strong>AWS::ImageBuilder</strong> - 9 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ImageBuilder.html">halaman resmi service</a></summary>

- [`AWS::ImageBuilder::Component`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-imagebuilder-component.html)
- [`AWS::ImageBuilder::ContainerRecipe`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-imagebuilder-containerrecipe.html)
- [`AWS::ImageBuilder::DistributionConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-imagebuilder-distributionconfiguration.html)
- [`AWS::ImageBuilder::Image`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-imagebuilder-image.html)
- [`AWS::ImageBuilder::ImagePipeline`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-imagebuilder-imagepipeline.html)
- [`AWS::ImageBuilder::ImageRecipe`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-imagebuilder-imagerecipe.html)
- [`AWS::ImageBuilder::InfrastructureConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-imagebuilder-infrastructureconfiguration.html)
- [`AWS::ImageBuilder::LifecyclePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-imagebuilder-lifecyclepolicy.html)
- [`AWS::ImageBuilder::Workflow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-imagebuilder-workflow.html)

</details>

<details>
<summary><strong>AWS::Inspector</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Inspector.html">halaman resmi service</a></summary>

- [`AWS::Inspector::AssessmentTarget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-inspector-assessmenttarget.html)
- [`AWS::Inspector::AssessmentTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-inspector-assessmenttemplate.html)
- [`AWS::Inspector::ResourceGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-inspector-resourcegroup.html)

</details>

<details>
<summary><strong>AWS::InspectorV2</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_InspectorV2.html">halaman resmi service</a></summary>

- [`AWS::InspectorV2::CisScanConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-inspectorv2-cisscanconfiguration.html)
- [`AWS::InspectorV2::CodeSecurityIntegration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-inspectorv2-codesecurityintegration.html)
- [`AWS::InspectorV2::CodeSecurityScanConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-inspectorv2-codesecurityscanconfiguration.html)
- [`AWS::InspectorV2::Connector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-inspectorv2-connector.html)
- [`AWS::InspectorV2::Filter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-inspectorv2-filter.html)

</details>

<details>
<summary><strong>AWS::Interconnect</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Interconnect.html">halaman resmi service</a></summary>

- [`AWS::Interconnect::Connection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-interconnect-connection.html)

</details>

<details>
<summary><strong>AWS::InternetMonitor</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_InternetMonitor.html">halaman resmi service</a></summary>

- [`AWS::InternetMonitor::Monitor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-internetmonitor-monitor.html)

</details>

<details>
<summary><strong>AWS::Invoicing</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Invoicing.html">halaman resmi service</a></summary>

- [`AWS::Invoicing::InvoiceUnit`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-invoicing-invoiceunit.html)
- [`AWS::Invoicing::ProcurementPortalPreference`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-invoicing-procurementportalpreference.html)

</details>

<details>
<summary><strong>AWS::IoT</strong> - 33 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoT.html">halaman resmi service</a></summary>

- [`AWS::IoT::AccountAuditConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-accountauditconfiguration.html)
- [`AWS::IoT::Authorizer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-authorizer.html)
- [`AWS::IoT::BillingGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-billinggroup.html)
- [`AWS::IoT::CACertificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-cacertificate.html)
- [`AWS::IoT::Certificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-certificate.html)
- [`AWS::IoT::CertificateProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-certificateprovider.html)
- [`AWS::IoT::Command`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-command.html)
- [`AWS::IoT::CustomMetric`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-custommetric.html)
- [`AWS::IoT::Dimension`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-dimension.html)
- [`AWS::IoT::DomainConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-domainconfiguration.html)
- [`AWS::IoT::EncryptionConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-encryptionconfiguration.html)
- [`AWS::IoT::FleetMetric`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-fleetmetric.html)
- [`AWS::IoT::Job`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-job.html)
- [`AWS::IoT::JobTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-jobtemplate.html)
- [`AWS::IoT::Logging`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-logging.html)
- [`AWS::IoT::MitigationAction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-mitigationaction.html)
- [`AWS::IoT::OTAUpdate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-otaupdate.html)
- [`AWS::IoT::Policy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-policy.html)
- [`AWS::IoT::PolicyPrincipalAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-policyprincipalattachment.html)
- [`AWS::IoT::ProvisioningTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-provisioningtemplate.html)
- [`AWS::IoT::ResourceSpecificLogging`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-resourcespecificlogging.html)
- [`AWS::IoT::RoleAlias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-rolealias.html)
- [`AWS::IoT::ScheduledAudit`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-scheduledaudit.html)
- [`AWS::IoT::SecurityProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-securityprofile.html)
- [`AWS::IoT::SoftwarePackage`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-softwarepackage.html)
- [`AWS::IoT::SoftwarePackageVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-softwarepackageversion.html)
- [`AWS::IoT::Stream`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-stream.html)
- [`AWS::IoT::Thing`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-thing.html)
- [`AWS::IoT::ThingGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-thinggroup.html)
- [`AWS::IoT::ThingPrincipalAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-thingprincipalattachment.html)
- [`AWS::IoT::ThingType`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-thingtype.html)
- [`AWS::IoT::TopicRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-topicrule.html)
- [`AWS::IoT::TopicRuleDestination`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iot-topicruledestination.html)

</details>

<details>
<summary><strong>AWS::IoTAnalytics</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTAnalytics.html">halaman resmi service</a></summary>

- [`AWS::IoTAnalytics::Channel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotanalytics-channel.html)
- [`AWS::IoTAnalytics::Dataset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotanalytics-dataset.html)
- [`AWS::IoTAnalytics::Datastore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotanalytics-datastore.html)
- [`AWS::IoTAnalytics::Pipeline`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotanalytics-pipeline.html)

</details>

<details>
<summary><strong>AWS::IoTCoreDeviceAdvisor</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTCoreDeviceAdvisor.html">halaman resmi service</a></summary>

- [`AWS::IoTCoreDeviceAdvisor::SuiteDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotcoredeviceadvisor-suitedefinition.html)

</details>

<details>
<summary><strong>AWS::IoTFleetWise</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTFleetWise.html">halaman resmi service</a></summary>

- [`AWS::IoTFleetWise::Campaign`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotfleetwise-campaign.html)
- [`AWS::IoTFleetWise::DecoderManifest`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotfleetwise-decodermanifest.html)
- [`AWS::IoTFleetWise::Fleet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotfleetwise-fleet.html)
- [`AWS::IoTFleetWise::ModelManifest`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotfleetwise-modelmanifest.html)
- [`AWS::IoTFleetWise::SignalCatalog`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotfleetwise-signalcatalog.html)
- [`AWS::IoTFleetWise::StateTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotfleetwise-statetemplate.html)
- [`AWS::IoTFleetWise::Vehicle`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotfleetwise-vehicle.html)

</details>

<details>
<summary><strong>AWS::IoTManagedIntegrations</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTManagedIntegrations.html">halaman resmi service</a></summary>

- [`AWS::IoTManagedIntegrations::AccountAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotmanagedintegrations-accountassociation.html)
- [`AWS::IoTManagedIntegrations::CloudConnector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotmanagedintegrations-cloudconnector.html)
- [`AWS::IoTManagedIntegrations::CredentialLocker`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotmanagedintegrations-credentiallocker.html)
- [`AWS::IoTManagedIntegrations::ManagedThing`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotmanagedintegrations-managedthing.html)
- [`AWS::IoTManagedIntegrations::OtaTask`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotmanagedintegrations-otatask.html)
- [`AWS::IoTManagedIntegrations::ProvisioningProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotmanagedintegrations-provisioningprofile.html)

</details>

<details>
<summary><strong>AWS::IoTSecureTunneling</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTSecureTunneling.html">halaman resmi service</a></summary>

- [`AWS::IoTSecureTunneling::Tunnel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsecuretunneling-tunnel.html)

</details>

<details>
<summary><strong>AWS::IoTSiteWise</strong> - 13 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTSiteWise.html">halaman resmi service</a></summary>

- [`AWS::IoTSiteWise::AccessPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-accesspolicy.html)
- [`AWS::IoTSiteWise::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-application.html)
- [`AWS::IoTSiteWise::Asset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-asset.html)
- [`AWS::IoTSiteWise::AssetModel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-assetmodel.html)
- [`AWS::IoTSiteWise::ComputationModel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-computationmodel.html)
- [`AWS::IoTSiteWise::Dashboard`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-dashboard.html)
- [`AWS::IoTSiteWise::Dataset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-dataset.html)
- [`AWS::IoTSiteWise::Gateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-gateway.html)
- [`AWS::IoTSiteWise::Pipeline`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-pipeline.html)
- [`AWS::IoTSiteWise::Portal`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-portal.html)
- [`AWS::IoTSiteWise::Project`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-project.html)
- [`AWS::IoTSiteWise::Task`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-task.html)
- [`AWS::IoTSiteWise::Workspace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotsitewise-workspace.html)

</details>

<details>
<summary><strong>AWS::IoTThingsGraph</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTThingsGraph.html">halaman resmi service</a></summary>

- [`AWS::IoTThingsGraph::FlowTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotthingsgraph-flowtemplate.html)

</details>

<details>
<summary><strong>AWS::IoTTwinMaker</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTTwinMaker.html">halaman resmi service</a></summary>

- [`AWS::IoTTwinMaker::ComponentType`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iottwinmaker-componenttype.html)
- [`AWS::IoTTwinMaker::Entity`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iottwinmaker-entity.html)
- [`AWS::IoTTwinMaker::Scene`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iottwinmaker-scene.html)
- [`AWS::IoTTwinMaker::SyncJob`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iottwinmaker-syncjob.html)
- [`AWS::IoTTwinMaker::Workspace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iottwinmaker-workspace.html)

</details>

<details>
<summary><strong>AWS::IoTWireless</strong> - 11 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IoTWireless.html">halaman resmi service</a></summary>

- [`AWS::IoTWireless::Destination`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotwireless-destination.html)
- [`AWS::IoTWireless::DeviceProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotwireless-deviceprofile.html)
- [`AWS::IoTWireless::FuotaTask`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotwireless-fuotatask.html)
- [`AWS::IoTWireless::MulticastGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotwireless-multicastgroup.html)
- [`AWS::IoTWireless::NetworkAnalyzerConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotwireless-networkanalyzerconfiguration.html)
- [`AWS::IoTWireless::PartnerAccount`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotwireless-partneraccount.html)
- [`AWS::IoTWireless::ServiceProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotwireless-serviceprofile.html)
- [`AWS::IoTWireless::TaskDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotwireless-taskdefinition.html)
- [`AWS::IoTWireless::WirelessDevice`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotwireless-wirelessdevice.html)
- [`AWS::IoTWireless::WirelessDeviceImportTask`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotwireless-wirelessdeviceimporttask.html)
- [`AWS::IoTWireless::WirelessGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iotwireless-wirelessgateway.html)

</details>

<details>
<summary><strong>AWS::IVS</strong> - 11 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IVS.html">halaman resmi service</a></summary>

- [`AWS::IVS::AdConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivs-adconfiguration.html)
- [`AWS::IVS::Channel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivs-channel.html)
- [`AWS::IVS::EncoderConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivs-encoderconfiguration.html)
- [`AWS::IVS::IngestConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivs-ingestconfiguration.html)
- [`AWS::IVS::PlaybackKeyPair`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivs-playbackkeypair.html)
- [`AWS::IVS::PlaybackRestrictionPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivs-playbackrestrictionpolicy.html)
- [`AWS::IVS::PublicKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivs-publickey.html)
- [`AWS::IVS::RecordingConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivs-recordingconfiguration.html)
- [`AWS::IVS::Stage`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivs-stage.html)
- [`AWS::IVS::StorageConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivs-storageconfiguration.html)
- [`AWS::IVS::StreamKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivs-streamkey.html)

</details>

<details>
<summary><strong>AWS::IVSChat</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_IVSChat.html">halaman resmi service</a></summary>

- [`AWS::IVSChat::LoggingConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivschat-loggingconfiguration.html)
- [`AWS::IVSChat::Room`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ivschat-room.html)

</details>

<details>
<summary><strong>AWS::KafkaConnect</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KafkaConnect.html">halaman resmi service</a></summary>

- [`AWS::KafkaConnect::Connector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kafkaconnect-connector.html)
- [`AWS::KafkaConnect::CustomPlugin`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kafkaconnect-customplugin.html)
- [`AWS::KafkaConnect::WorkerConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kafkaconnect-workerconfiguration.html)

</details>

<details>
<summary><strong>AWS::Kendra</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Kendra.html">halaman resmi service</a></summary>

- [`AWS::Kendra::DataSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kendra-datasource.html)
- [`AWS::Kendra::Faq`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kendra-faq.html)
- [`AWS::Kendra::FeaturedResultsSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kendra-featuredresultsset.html)
- [`AWS::Kendra::Index`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kendra-index.html)
- [`AWS::Kendra::QuerySuggestionsBlockList`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kendra-querysuggestionsblocklist.html)
- [`AWS::Kendra::Thesaurus`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kendra-thesaurus.html)

</details>

<details>
<summary><strong>AWS::KendraRanking</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KendraRanking.html">halaman resmi service</a></summary>

- [`AWS::KendraRanking::ExecutionPlan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kendraranking-executionplan.html)

</details>

<details>
<summary><strong>AWS::Kinesis</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Kinesis.html">halaman resmi service</a></summary>

- [`AWS::Kinesis::Channel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesis-channel.html)
- [`AWS::Kinesis::Queue`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesis-queue.html)
- [`AWS::Kinesis::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesis-resourcepolicy.html)
- [`AWS::Kinesis::Stream`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesis-stream.html)
- [`AWS::Kinesis::StreamConsumer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesis-streamconsumer.html)

</details>

<details>
<summary><strong>AWS::KinesisAnalytics</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KinesisAnalytics.html">halaman resmi service</a></summary>

- [`AWS::KinesisAnalytics::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesisanalytics-application.html)
- [`AWS::KinesisAnalytics::ApplicationOutput`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesisanalytics-applicationoutput.html)
- [`AWS::KinesisAnalytics::ApplicationReferenceDataSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesisanalytics-applicationreferencedatasource.html)

</details>

<details>
<summary><strong>AWS::KinesisAnalyticsV2</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KinesisAnalyticsV2.html">halaman resmi service</a></summary>

- [`AWS::KinesisAnalyticsV2::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesisanalyticsv2-application.html)
- [`AWS::KinesisAnalyticsV2::ApplicationCloudWatchLoggingOption`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesisanalyticsv2-applicationcloudwatchloggingoption.html)
- [`AWS::KinesisAnalyticsV2::ApplicationOutput`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesisanalyticsv2-applicationoutput.html)
- [`AWS::KinesisAnalyticsV2::ApplicationReferenceDataSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesisanalyticsv2-applicationreferencedatasource.html)
- [`AWS::KinesisAnalyticsV2::Snapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesisanalyticsv2-snapshot.html)

</details>

<details>
<summary><strong>AWS::KinesisFirehose</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KinesisFirehose.html">halaman resmi service</a></summary>

- [`AWS::KinesisFirehose::DeliveryStream`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesisfirehose-deliverystream.html)

</details>

<details>
<summary><strong>AWS::KinesisVideo</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KinesisVideo.html">halaman resmi service</a></summary>

- [`AWS::KinesisVideo::SignalingChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesisvideo-signalingchannel.html)
- [`AWS::KinesisVideo::Stream`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kinesisvideo-stream.html)

</details>

<details>
<summary><strong>AWS::KMS</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_KMS.html">halaman resmi service</a></summary>

- [`AWS::KMS::Alias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kms-alias.html)
- [`AWS::KMS::Key`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kms-key.html)
- [`AWS::KMS::ReplicaKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-kms-replicakey.html)

</details>

<details>
<summary><strong>AWS::LakeFormation</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LakeFormation.html">halaman resmi service</a></summary>

- [`AWS::LakeFormation::DataCellsFilter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lakeformation-datacellsfilter.html)
- [`AWS::LakeFormation::DataLakeSettings`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lakeformation-datalakesettings.html)
- [`AWS::LakeFormation::Permissions`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lakeformation-permissions.html)
- [`AWS::LakeFormation::PrincipalPermissions`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lakeformation-principalpermissions.html)
- [`AWS::LakeFormation::Resource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lakeformation-resource.html)
- [`AWS::LakeFormation::Tag`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lakeformation-tag.html)
- [`AWS::LakeFormation::TagAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lakeformation-tagassociation.html)

</details>

<details>
<summary><strong>AWS::Lambda</strong> - 21 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Lambda.html">halaman resmi service</a></summary>

- [`AWS::Lambda::Alias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-alias.html)
- [`AWS::Lambda::CapacityProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-capacityprovider.html)
- [`AWS::Lambda::CodeSigningConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-codesigningconfig.html)
- [`AWS::Lambda::EventInvokeConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-eventinvokeconfig.html)
- [`AWS::Lambda::EventSourceMapping`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-eventsourcemapping.html)
- [`AWS::Lambda::Function`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-function.html)
- [`AWS::Lambda::Layer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-layer.html)
- [`AWS::Lambda::LayerVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-layerversion.html)
- [`AWS::Lambda::LayerVersionPermission`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-layerversionpermission.html)
- [`AWS::Lambda::MicrovmImage`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-microvmimage.html)
- [`AWS::Lambda::NetworkConnector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-networkconnector.html)
- [`AWS::Lambda::Permission`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-permission.html)
- [`AWS::Lambda::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-resourcepolicy.html)
- [`AWS::Lambda::Runtime`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-runtime.html)
- [`AWS::Lambda::RuntimeAlias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-runtimealias.html)
- [`AWS::Lambda::RuntimeVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-runtimeversion.html)
- [`AWS::Lambda::Url`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-url.html)
- [`AWS::Lambda::Version`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-version.html)
- [`AWS::Lambda::WebFunction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-webfunction.html)
- [`AWS::Lambda::WebFunctionEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-webfunctionendpoint.html)
- [`AWS::Lambda::WebFunctionRevision`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-webfunctionrevision.html)

</details>

<details>
<summary><strong>AWS::LaunchWizard</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LaunchWizard.html">halaman resmi service</a></summary>

- [`AWS::LaunchWizard::Deployment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-launchwizard-deployment.html)

</details>

<details>
<summary><strong>AWS::Lex</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Lex.html">halaman resmi service</a></summary>

- [`AWS::Lex::Bot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lex-bot.html)
- [`AWS::Lex::BotAlias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lex-botalias.html)
- [`AWS::Lex::BotVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lex-botversion.html)
- [`AWS::Lex::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lex-resourcepolicy.html)

</details>

<details>
<summary><strong>AWS::LicenseManager</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LicenseManager.html">halaman resmi service</a></summary>

- [`AWS::LicenseManager::Grant`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-licensemanager-grant.html)
- [`AWS::LicenseManager::License`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-licensemanager-license.html)
- [`AWS::LicenseManager::LicenseAssetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-licensemanager-licenseassetgroup.html)
- [`AWS::LicenseManager::LicenseAssetRuleSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-licensemanager-licenseassetruleset.html)
- [`AWS::LicenseManager::LicenseConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-licensemanager-licenseconfiguration.html)
- [`AWS::LicenseManager::ReportGenerator`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-licensemanager-reportgenerator.html)

</details>

<details>
<summary><strong>AWS::LicenseManagerLinuxSubscriptions</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LicenseManagerLinuxSubscriptions.html">halaman resmi service</a></summary>

- [`AWS::LicenseManagerLinuxSubscriptions::SubscriptionProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-licensemanagerlinuxsubscriptions-subscriptionprovider.html)

</details>

<details>
<summary><strong>AWS::LicenseManagerUserSubscriptions</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LicenseManagerUserSubscriptions.html">halaman resmi service</a></summary>

- [`AWS::LicenseManagerUserSubscriptions::LicenseServerEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-licensemanagerusersubscriptions-licenseserverendpoint.html)

</details>

<details>
<summary><strong>AWS::Lightsail</strong> - 17 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Lightsail.html">halaman resmi service</a></summary>

- [`AWS::Lightsail::Alarm`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-alarm.html)
- [`AWS::Lightsail::Bucket`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-bucket.html)
- [`AWS::Lightsail::Certificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-certificate.html)
- [`AWS::Lightsail::ContactMethod`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-contactmethod.html)
- [`AWS::Lightsail::Container`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-container.html)
- [`AWS::Lightsail::Database`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-database.html)
- [`AWS::Lightsail::DatabaseSnapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-databasesnapshot.html)
- [`AWS::Lightsail::Disk`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-disk.html)
- [`AWS::Lightsail::DiskSnapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-disksnapshot.html)
- [`AWS::Lightsail::Distribution`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-distribution.html)
- [`AWS::Lightsail::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-domain.html)
- [`AWS::Lightsail::Instance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-instance.html)
- [`AWS::Lightsail::InstanceSnapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-instancesnapshot.html)
- [`AWS::Lightsail::KeyPair`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-keypair.html)
- [`AWS::Lightsail::LoadBalancer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-loadbalancer.html)
- [`AWS::Lightsail::LoadBalancerTlsCertificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-loadbalancertlscertificate.html)
- [`AWS::Lightsail::StaticIp`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lightsail-staticip.html)

</details>

<details>
<summary><strong>AWS::Location</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Location.html">halaman resmi service</a></summary>

- [`AWS::Location::APIKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-location-apikey.html)
- [`AWS::Location::GeofenceCollection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-location-geofencecollection.html)
- [`AWS::Location::Map`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-location-map.html)
- [`AWS::Location::PlaceIndex`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-location-placeindex.html)
- [`AWS::Location::RouteCalculator`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-location-routecalculator.html)
- [`AWS::Location::Tracker`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-location-tracker.html)
- [`AWS::Location::TrackerConsumer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-location-trackerconsumer.html)

</details>

<details>
<summary><strong>AWS::Logs</strong> - 16 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Logs.html">halaman resmi service</a></summary>

- [`AWS::Logs::AccountPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-accountpolicy.html)
- [`AWS::Logs::Delivery`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-delivery.html)
- [`AWS::Logs::DeliveryDestination`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-deliverydestination.html)
- [`AWS::Logs::DeliverySource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-deliverysource.html)
- [`AWS::Logs::Destination`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-destination.html)
- [`AWS::Logs::Integration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-integration.html)
- [`AWS::Logs::LogAnomalyDetector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-loganomalydetector.html)
- [`AWS::Logs::LogGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-loggroup.html)
- [`AWS::Logs::LogStream`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-logstream.html)
- [`AWS::Logs::MetricFilter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-metricfilter.html)
- [`AWS::Logs::QueryDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-querydefinition.html)
- [`AWS::Logs::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-resourcepolicy.html)
- [`AWS::Logs::ScheduledQuery`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-scheduledquery.html)
- [`AWS::Logs::StorageTierPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-storagetierpolicy.html)
- [`AWS::Logs::SubscriptionFilter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-subscriptionfilter.html)
- [`AWS::Logs::Transformer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-transformer.html)

</details>

<details>
<summary><strong>AWS::LookoutEquipment</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LookoutEquipment.html">halaman resmi service</a></summary>

- [`AWS::LookoutEquipment::InferenceScheduler`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lookoutequipment-inferencescheduler.html)

</details>

<details>
<summary><strong>AWS::M2</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_M2.html">halaman resmi service</a></summary>

- [`AWS::M2::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-m2-application.html)
- [`AWS::M2::Deployment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-m2-deployment.html)
- [`AWS::M2::Environment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-m2-environment.html)

</details>

<details>
<summary><strong>AWS::Macie</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Macie.html">halaman resmi service</a></summary>

- [`AWS::Macie::AllowList`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-macie-allowlist.html)
- [`AWS::Macie::CustomDataIdentifier`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-macie-customdataidentifier.html)
- [`AWS::Macie::FindingsFilter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-macie-findingsfilter.html)
- [`AWS::Macie::Member`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-macie-member.html)
- [`AWS::Macie::Session`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-macie-session.html)

</details>

<details>
<summary><strong>AWS::ManagedBlockchain</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ManagedBlockchain.html">halaman resmi service</a></summary>

- [`AWS::ManagedBlockchain::Accessor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-managedblockchain-accessor.html)
- [`AWS::ManagedBlockchain::Member`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-managedblockchain-member.html)
- [`AWS::ManagedBlockchain::Node`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-managedblockchain-node.html)

</details>

<details>
<summary><strong>AWS::MediaConnect</strong> - 15 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaConnect.html">halaman resmi service</a></summary>

- [`AWS::MediaConnect::Bridge`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-bridge.html)
- [`AWS::MediaConnect::BridgeOutput`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-bridgeoutput.html)
- [`AWS::MediaConnect::BridgeSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-bridgesource.html)
- [`AWS::MediaConnect::DestinationEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-destinationendpoint.html)
- [`AWS::MediaConnect::Flow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-flow.html)
- [`AWS::MediaConnect::FlowEntitlement`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-flowentitlement.html)
- [`AWS::MediaConnect::FlowMediaStream`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-flowmediastream.html)
- [`AWS::MediaConnect::FlowOutput`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-flowoutput.html)
- [`AWS::MediaConnect::FlowSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-flowsource.html)
- [`AWS::MediaConnect::FlowVpcInterface`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-flowvpcinterface.html)
- [`AWS::MediaConnect::Gateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-gateway.html)
- [`AWS::MediaConnect::RouterInput`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-routerinput.html)
- [`AWS::MediaConnect::RouterNetworkInterface`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-routernetworkinterface.html)
- [`AWS::MediaConnect::RouterOutput`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-routeroutput.html)
- [`AWS::MediaConnect::SourceEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconnect-sourceendpoint.html)

</details>

<details>
<summary><strong>AWS::MediaConvert</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaConvert.html">halaman resmi service</a></summary>

- [`AWS::MediaConvert::CertificateAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconvert-certificateassociation.html)
- [`AWS::MediaConvert::JobTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconvert-jobtemplate.html)
- [`AWS::MediaConvert::Preset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconvert-preset.html)
- [`AWS::MediaConvert::Queue`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediaconvert-queue.html)

</details>

<details>
<summary><strong>AWS::MediaLive</strong> - 15 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaLive.html">halaman resmi service</a></summary>

- [`AWS::MediaLive::Channel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-channel.html)
- [`AWS::MediaLive::ChannelPlacementGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-channelplacementgroup.html)
- [`AWS::MediaLive::CloudWatchAlarmTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-cloudwatchalarmtemplate.html)
- [`AWS::MediaLive::CloudWatchAlarmTemplateGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-cloudwatchalarmtemplategroup.html)
- [`AWS::MediaLive::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-cluster.html)
- [`AWS::MediaLive::EventBridgeRuleTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-eventbridgeruletemplate.html)
- [`AWS::MediaLive::EventBridgeRuleTemplateGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-eventbridgeruletemplategroup.html)
- [`AWS::MediaLive::Input`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-input.html)
- [`AWS::MediaLive::InputSecurityGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-inputsecuritygroup.html)
- [`AWS::MediaLive::Multiplex`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-multiplex.html)
- [`AWS::MediaLive::Multiplexprogram`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-multiplexprogram.html)
- [`AWS::MediaLive::Network`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-network.html)
- [`AWS::MediaLive::Node`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-node.html)
- [`AWS::MediaLive::SdiSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-sdisource.html)
- [`AWS::MediaLive::SignalMap`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-medialive-signalmap.html)

</details>

<details>
<summary><strong>AWS::MediaPackage</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaPackage.html">halaman resmi service</a></summary>

- [`AWS::MediaPackage::Asset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediapackage-asset.html)
- [`AWS::MediaPackage::Channel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediapackage-channel.html)
- [`AWS::MediaPackage::OriginEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediapackage-originendpoint.html)
- [`AWS::MediaPackage::PackagingConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediapackage-packagingconfiguration.html)
- [`AWS::MediaPackage::PackagingGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediapackage-packaginggroup.html)

</details>

<details>
<summary><strong>AWS::MediaPackageV2</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaPackageV2.html">halaman resmi service</a></summary>

- [`AWS::MediaPackageV2::Channel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediapackagev2-channel.html)
- [`AWS::MediaPackageV2::ChannelGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediapackagev2-channelgroup.html)
- [`AWS::MediaPackageV2::ChannelPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediapackagev2-channelpolicy.html)
- [`AWS::MediaPackageV2::OriginEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediapackagev2-originendpoint.html)
- [`AWS::MediaPackageV2::OriginEndpointPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediapackagev2-originendpointpolicy.html)

</details>

<details>
<summary><strong>AWS::MediaStore</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaStore.html">halaman resmi service</a></summary>

- [`AWS::MediaStore::Container`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediastore-container.html)

</details>

<details>
<summary><strong>AWS::MediaTailor</strong> - 9 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MediaTailor.html">halaman resmi service</a></summary>

- [`AWS::MediaTailor::Channel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediatailor-channel.html)
- [`AWS::MediaTailor::ChannelPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediatailor-channelpolicy.html)
- [`AWS::MediaTailor::Function`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediatailor-function.html)
- [`AWS::MediaTailor::LiveSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediatailor-livesource.html)
- [`AWS::MediaTailor::PlaybackConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediatailor-playbackconfiguration.html)
- [`AWS::MediaTailor::PrefetchSchedule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediatailor-prefetchschedule.html)
- [`AWS::MediaTailor::Program`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediatailor-program.html)
- [`AWS::MediaTailor::SourceLocation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediatailor-sourcelocation.html)
- [`AWS::MediaTailor::VodSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mediatailor-vodsource.html)

</details>

<details>
<summary><strong>AWS::MemoryDB</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MemoryDB.html">halaman resmi service</a></summary>

- [`AWS::MemoryDB::ACL`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-memorydb-acl.html)
- [`AWS::MemoryDB::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-memorydb-cluster.html)
- [`AWS::MemoryDB::MultiRegionCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-memorydb-multiregioncluster.html)
- [`AWS::MemoryDB::ParameterGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-memorydb-parametergroup.html)
- [`AWS::MemoryDB::Snapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-memorydb-snapshot.html)
- [`AWS::MemoryDB::SubnetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-memorydb-subnetgroup.html)
- [`AWS::MemoryDB::User`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-memorydb-user.html)

</details>

<details>
<summary><strong>AWS::MGN</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MGN.html">halaman resmi service</a></summary>

- [`AWS::MGN::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mgn-application.html)
- [`AWS::MGN::Connector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mgn-connector.html)
- [`AWS::MGN::LaunchConfigurationTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mgn-launchconfigurationtemplate.html)
- [`AWS::MGN::NetworkMigrationDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mgn-networkmigrationdefinition.html)
- [`AWS::MGN::ReplicationConfigurationTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mgn-replicationconfigurationtemplate.html)
- [`AWS::MGN::Wave`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mgn-wave.html)

</details>

<details>
<summary><strong>AWS::MPA</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MPA.html">halaman resmi service</a></summary>

- [`AWS::MPA::ApprovalTeam`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mpa-approvalteam.html)
- [`AWS::MPA::IdentitySource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mpa-identitysource.html)

</details>

<details>
<summary><strong>AWS::MSK</strong> - 9 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MSK.html">halaman resmi service</a></summary>

- [`AWS::MSK::BatchScramSecret`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-msk-batchscramsecret.html)
- [`AWS::MSK::Channel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-msk-channel.html)
- [`AWS::MSK::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-msk-cluster.html)
- [`AWS::MSK::ClusterPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-msk-clusterpolicy.html)
- [`AWS::MSK::Configuration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-msk-configuration.html)
- [`AWS::MSK::Replicator`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-msk-replicator.html)
- [`AWS::MSK::ServerlessCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-msk-serverlesscluster.html)
- [`AWS::MSK::Topic`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-msk-topic.html)
- [`AWS::MSK::VpcConnection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-msk-vpcconnection.html)

</details>

<details>
<summary><strong>AWS::MWAA</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MWAA.html">halaman resmi service</a></summary>

- [`AWS::MWAA::Environment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mwaa-environment.html)

</details>

<details>
<summary><strong>AWS::MWAAServerless</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_MWAAServerless.html">halaman resmi service</a></summary>

- [`AWS::MWAAServerless::Workflow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mwaaserverless-workflow.html)

</details>

<details>
<summary><strong>AWS::Neptune</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Neptune.html">halaman resmi service</a></summary>

- [`AWS::Neptune::DBCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-neptune-dbcluster.html)
- [`AWS::Neptune::DBClusterParameterGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-neptune-dbclusterparametergroup.html)
- [`AWS::Neptune::DBInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-neptune-dbinstance.html)
- [`AWS::Neptune::DBParameterGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-neptune-dbparametergroup.html)
- [`AWS::Neptune::DBSubnetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-neptune-dbsubnetgroup.html)
- [`AWS::Neptune::EventSubscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-neptune-eventsubscription.html)
- [`AWS::Neptune::GlobalCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-neptune-globalcluster.html)

</details>

<details>
<summary><strong>AWS::NeptuneGraph</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NeptuneGraph.html">halaman resmi service</a></summary>

- [`AWS::NeptuneGraph::Graph`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-neptunegraph-graph.html)
- [`AWS::NeptuneGraph::GraphSnapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-neptunegraph-graphsnapshot.html)
- [`AWS::NeptuneGraph::PrivateGraphEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-neptunegraph-privategraphendpoint.html)

</details>

<details>
<summary><strong>AWS::NetworkFirewall</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NetworkFirewall.html">halaman resmi service</a></summary>

- [`AWS::NetworkFirewall::ContainerAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkfirewall-containerassociation.html)
- [`AWS::NetworkFirewall::Firewall`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkfirewall-firewall.html)
- [`AWS::NetworkFirewall::FirewallPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkfirewall-firewallpolicy.html)
- [`AWS::NetworkFirewall::LoggingConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkfirewall-loggingconfiguration.html)
- [`AWS::NetworkFirewall::RuleGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkfirewall-rulegroup.html)
- [`AWS::NetworkFirewall::TLSInspectionConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkfirewall-tlsinspectionconfiguration.html)
- [`AWS::NetworkFirewall::VpcEndpointAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkfirewall-vpcendpointassociation.html)

</details>

<details>
<summary><strong>AWS::NetworkFlowMonitor</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NetworkFlowMonitor.html">halaman resmi service</a></summary>

- [`AWS::NetworkFlowMonitor::Monitor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkflowmonitor-monitor.html)
- [`AWS::NetworkFlowMonitor::PerformanceMonitor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkflowmonitor-performancemonitor.html)
- [`AWS::NetworkFlowMonitor::Scope`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkflowmonitor-scope.html)

</details>

<details>
<summary><strong>AWS::NetworkManager</strong> - 21 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NetworkManager.html">halaman resmi service</a></summary>

- [`AWS::NetworkManager::ConnectAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-connectattachment.html)
- [`AWS::NetworkManager::ConnectPeer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-connectpeer.html)
- [`AWS::NetworkManager::Connection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-connection.html)
- [`AWS::NetworkManager::ContextStore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-contextstore.html)
- [`AWS::NetworkManager::ContextStoreAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-contextstoreassociation.html)
- [`AWS::NetworkManager::CoreNetwork`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-corenetwork.html)
- [`AWS::NetworkManager::CoreNetworkPrefixListAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-corenetworkprefixlistassociation.html)
- [`AWS::NetworkManager::CustomerGatewayAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-customergatewayassociation.html)
- [`AWS::NetworkManager::Device`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-device.html)
- [`AWS::NetworkManager::DirectConnectGatewayAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-directconnectgatewayattachment.html)
- [`AWS::NetworkManager::GlobalNetwork`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-globalnetwork.html)
- [`AWS::NetworkManager::Link`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-link.html)
- [`AWS::NetworkManager::LinkAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-linkassociation.html)
- [`AWS::NetworkManager::Site`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-site.html)
- [`AWS::NetworkManager::SiteToSiteVpnAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-sitetositevpnattachment.html)
- [`AWS::NetworkManager::SseConnect`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-sseconnect.html)
- [`AWS::NetworkManager::SseConnectTransitGatewayAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-sseconnecttransitgatewayattachment.html)
- [`AWS::NetworkManager::TransitGatewayPeering`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-transitgatewaypeering.html)
- [`AWS::NetworkManager::TransitGatewayRegistration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-transitgatewayregistration.html)
- [`AWS::NetworkManager::TransitGatewayRouteTableAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-transitgatewayroutetableattachment.html)
- [`AWS::NetworkManager::VpcAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmanager-vpcattachment.html)

</details>

<details>
<summary><strong>AWS::NetworkMonitor</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NetworkMonitor.html">halaman resmi service</a></summary>

- [`AWS::NetworkMonitor::Monitor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmonitor-monitor.html)
- [`AWS::NetworkMonitor::Probe`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networkmonitor-probe.html)

</details>

<details>
<summary><strong>AWS::NetworkSecurityManager</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NetworkSecurityManager.html">halaman resmi service</a></summary>

- [`AWS::NetworkSecurityManager::Deployment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networksecuritymanager-deployment.html)
- [`AWS::NetworkSecurityManager::Policy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networksecuritymanager-policy.html)
- [`AWS::NetworkSecurityManager::Rule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networksecuritymanager-rule.html)
- [`AWS::NetworkSecurityManager::Scope`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networksecuritymanager-scope.html)
- [`AWS::NetworkSecurityManager::Template`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-networksecuritymanager-template.html)

</details>

<details>
<summary><strong>AWS::NimbleStudio</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NimbleStudio.html">halaman resmi service</a></summary>

- [`AWS::NimbleStudio::Studio`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-nimblestudio-studio.html)

</details>

<details>
<summary><strong>AWS::Notifications</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Notifications.html">halaman resmi service</a></summary>

- [`AWS::Notifications::ChannelAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-notifications-channelassociation.html)
- [`AWS::Notifications::EventRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-notifications-eventrule.html)
- [`AWS::Notifications::ManagedNotificationAccountContactAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-notifications-managednotificationaccountcontactassociation.html)
- [`AWS::Notifications::ManagedNotificationAdditionalChannelAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-notifications-managednotificationadditionalchannelassociation.html)
- [`AWS::Notifications::NotificationConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-notifications-notificationconfiguration.html)
- [`AWS::Notifications::NotificationHub`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-notifications-notificationhub.html)
- [`AWS::Notifications::OrganizationalUnitAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-notifications-organizationalunitassociation.html)

</details>

<details>
<summary><strong>AWS::NotificationsContacts</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NotificationsContacts.html">halaman resmi service</a></summary>

- [`AWS::NotificationsContacts::EmailContact`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-notificationscontacts-emailcontact.html)

</details>

<details>
<summary><strong>AWS::NovaAct</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_NovaAct.html">halaman resmi service</a></summary>

- [`AWS::NovaAct::WorkflowDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-novaact-workflowdefinition.html)

</details>

<details>
<summary><strong>AWS::Oam</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Oam.html">halaman resmi service</a></summary>

- [`AWS::Oam::Link`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-oam-link.html)
- [`AWS::Oam::Sink`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-oam-sink.html)

</details>

<details>
<summary><strong>AWS::ObservabilityAdmin</strong> - 8 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ObservabilityAdmin.html">halaman resmi service</a></summary>

- [`AWS::ObservabilityAdmin::Connector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-observabilityadmin-connector.html)
- [`AWS::ObservabilityAdmin::DatasetIntegration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-observabilityadmin-datasetintegration.html)
- [`AWS::ObservabilityAdmin::OrganizationCentralizationRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-observabilityadmin-organizationcentralizationrule.html)
- [`AWS::ObservabilityAdmin::OrganizationTelemetryRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-observabilityadmin-organizationtelemetryrule.html)
- [`AWS::ObservabilityAdmin::S3TableIntegration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-observabilityadmin-s3tableintegration.html)
- [`AWS::ObservabilityAdmin::TelemetryEnrichment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-observabilityadmin-telemetryenrichment.html)
- [`AWS::ObservabilityAdmin::TelemetryPipelines`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-observabilityadmin-telemetrypipelines.html)
- [`AWS::ObservabilityAdmin::TelemetryRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-observabilityadmin-telemetryrule.html)

</details>

<details>
<summary><strong>AWS::ODB</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ODB.html">halaman resmi service</a></summary>

- [`AWS::ODB::AutonomousDatabase`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-odb-autonomousdatabase.html)
- [`AWS::ODB::AutonomousDatabaseBackup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-odb-autonomousdatabasebackup.html)
- [`AWS::ODB::CloudAutonomousVmCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-odb-cloudautonomousvmcluster.html)
- [`AWS::ODB::CloudExadataInfrastructure`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-odb-cloudexadatainfrastructure.html)
- [`AWS::ODB::CloudVmCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-odb-cloudvmcluster.html)
- [`AWS::ODB::OdbNetwork`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-odb-odbnetwork.html)
- [`AWS::ODB::OdbPeeringConnection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-odb-odbpeeringconnection.html)

</details>

<details>
<summary><strong>AWS::Omics</strong> - 9 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Omics.html">halaman resmi service</a></summary>

- [`AWS::Omics::AnnotationStore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-omics-annotationstore.html)
- [`AWS::Omics::Configuration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-omics-configuration.html)
- [`AWS::Omics::ReferenceStore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-omics-referencestore.html)
- [`AWS::Omics::RunCache`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-omics-runcache.html)
- [`AWS::Omics::RunGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-omics-rungroup.html)
- [`AWS::Omics::SequenceStore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-omics-sequencestore.html)
- [`AWS::Omics::VariantStore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-omics-variantstore.html)
- [`AWS::Omics::Workflow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-omics-workflow.html)
- [`AWS::Omics::WorkflowVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-omics-workflowversion.html)

</details>

<details>
<summary><strong>AWS::OpenSearch</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OpenSearch.html">halaman resmi service</a></summary>

- [`AWS::OpenSearch::DataSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearch-datasource.html)

</details>

<details>
<summary><strong>AWS::OpenSearchMemory</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OpenSearchMemory.html">halaman resmi service</a></summary>

- [`AWS::OpenSearchMemory::Space`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchmemory-space.html)

</details>

<details>
<summary><strong>AWS::OpenSearchServerless</strong> - 9 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OpenSearchServerless.html">halaman resmi service</a></summary>

- [`AWS::OpenSearchServerless::AccessPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchserverless-accesspolicy.html)
- [`AWS::OpenSearchServerless::Collection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchserverless-collection.html)
- [`AWS::OpenSearchServerless::CollectionGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchserverless-collectiongroup.html)
- [`AWS::OpenSearchServerless::CollectionIndex`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchserverless-collectionindex.html)
- [`AWS::OpenSearchServerless::Index`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchserverless-index.html)
- [`AWS::OpenSearchServerless::LifecyclePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchserverless-lifecyclepolicy.html)
- [`AWS::OpenSearchServerless::SecurityConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchserverless-securityconfig.html)
- [`AWS::OpenSearchServerless::SecurityPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchserverless-securitypolicy.html)
- [`AWS::OpenSearchServerless::VpcEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchserverless-vpcendpoint.html)

</details>

<details>
<summary><strong>AWS::OpenSearchService</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OpenSearchService.html">halaman resmi service</a></summary>

- [`AWS::OpenSearchService::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchservice-application.html)
- [`AWS::OpenSearchService::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchservice-domain.html)
- [`AWS::OpenSearchService::ReplicationPeer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opensearchservice-replicationpeer.html)

</details>

<details>
<summary><strong>AWS::OpsWorks</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OpsWorks.html">halaman resmi service</a></summary>

- [`AWS::OpsWorks::App`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opsworks-app.html)
- [`AWS::OpsWorks::ElasticLoadBalancerAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opsworks-elasticloadbalancerattachment.html)
- [`AWS::OpsWorks::Instance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opsworks-instance.html)
- [`AWS::OpsWorks::Layer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opsworks-layer.html)
- [`AWS::OpsWorks::Stack`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opsworks-stack.html)
- [`AWS::OpsWorks::UserProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opsworks-userprofile.html)
- [`AWS::OpsWorks::Volume`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-opsworks-volume.html)

</details>

<details>
<summary><strong>AWS::Organizations</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Organizations.html">halaman resmi service</a></summary>

- [`AWS::Organizations::Account`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-organizations-account.html)
- [`AWS::Organizations::Organization`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-organizations-organization.html)
- [`AWS::Organizations::OrganizationalUnit`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-organizations-organizationalunit.html)
- [`AWS::Organizations::Policy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-organizations-policy.html)
- [`AWS::Organizations::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-organizations-resourcepolicy.html)

</details>

<details>
<summary><strong>AWS::OSIS</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_OSIS.html">halaman resmi service</a></summary>

- [`AWS::OSIS::Pipeline`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-osis-pipeline.html)
- [`AWS::OSIS::PipelineEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-osis-pipelineendpoint.html)

</details>

<details>
<summary><strong>AWS::Outposts</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Outposts.html">halaman resmi service</a></summary>

- [`AWS::Outposts::Outpost`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-outposts-outpost.html)
- [`AWS::Outposts::Site`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-outposts-site.html)

</details>

<details>
<summary><strong>AWS::Panorama</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Panorama.html">halaman resmi service</a></summary>

- [`AWS::Panorama::ApplicationInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-panorama-applicationinstance.html)
- [`AWS::Panorama::Package`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-panorama-package.html)
- [`AWS::Panorama::PackageVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-panorama-packageversion.html)

</details>

<details>
<summary><strong>AWS::PaymentCryptography</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PaymentCryptography.html">halaman resmi service</a></summary>

- [`AWS::PaymentCryptography::Alias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-paymentcryptography-alias.html)
- [`AWS::PaymentCryptography::Key`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-paymentcryptography-key.html)

</details>

<details>
<summary><strong>AWS::PCAConnectorAD</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PCAConnectorAD.html">halaman resmi service</a></summary>

- [`AWS::PCAConnectorAD::Connector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pcaconnectorad-connector.html)
- [`AWS::PCAConnectorAD::DirectoryRegistration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pcaconnectorad-directoryregistration.html)
- [`AWS::PCAConnectorAD::ServicePrincipalName`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pcaconnectorad-serviceprincipalname.html)
- [`AWS::PCAConnectorAD::Template`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pcaconnectorad-template.html)
- [`AWS::PCAConnectorAD::TemplateGroupAccessControlEntry`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pcaconnectorad-templategroupaccesscontrolentry.html)

</details>

<details>
<summary><strong>AWS::PCAConnectorSCEP</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PCAConnectorSCEP.html">halaman resmi service</a></summary>

- [`AWS::PCAConnectorSCEP::Challenge`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pcaconnectorscep-challenge.html)
- [`AWS::PCAConnectorSCEP::Connector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pcaconnectorscep-connector.html)

</details>

<details>
<summary><strong>AWS::PCS</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PCS.html">halaman resmi service</a></summary>

- [`AWS::PCS::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pcs-cluster.html)
- [`AWS::PCS::ComputeNodeGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pcs-computenodegroup.html)
- [`AWS::PCS::Queue`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pcs-queue.html)

</details>

<details>
<summary><strong>AWS::Personalize</strong> - 9 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Personalize.html">halaman resmi service</a></summary>

- [`AWS::Personalize::Campaign`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-personalize-campaign.html)
- [`AWS::Personalize::Dataset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-personalize-dataset.html)
- [`AWS::Personalize::DatasetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-personalize-datasetgroup.html)
- [`AWS::Personalize::EventTracker`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-personalize-eventtracker.html)
- [`AWS::Personalize::Filter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-personalize-filter.html)
- [`AWS::Personalize::MetricAttribution`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-personalize-metricattribution.html)
- [`AWS::Personalize::Recommender`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-personalize-recommender.html)
- [`AWS::Personalize::Schema`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-personalize-schema.html)
- [`AWS::Personalize::Solution`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-personalize-solution.html)

</details>

<details>
<summary><strong>AWS::PI</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PI.html">halaman resmi service</a></summary>

- [`AWS::PI::PerfReports`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pi-perfreports.html)

</details>

<details>
<summary><strong>AWS::Pinpoint</strong> - 19 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Pinpoint.html">halaman resmi service</a></summary>

- [`AWS::Pinpoint::ADMChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-admchannel.html)
- [`AWS::Pinpoint::APNSChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-apnschannel.html)
- [`AWS::Pinpoint::APNSSandboxChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-apnssandboxchannel.html)
- [`AWS::Pinpoint::APNSVoipChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-apnsvoipchannel.html)
- [`AWS::Pinpoint::APNSVoipSandboxChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-apnsvoipsandboxchannel.html)
- [`AWS::Pinpoint::App`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-app.html)
- [`AWS::Pinpoint::ApplicationSettings`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-applicationsettings.html)
- [`AWS::Pinpoint::BaiduChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-baiduchannel.html)
- [`AWS::Pinpoint::Campaign`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-campaign.html)
- [`AWS::Pinpoint::EmailChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-emailchannel.html)
- [`AWS::Pinpoint::EmailTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-emailtemplate.html)
- [`AWS::Pinpoint::EventStream`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-eventstream.html)
- [`AWS::Pinpoint::GCMChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-gcmchannel.html)
- [`AWS::Pinpoint::InAppTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-inapptemplate.html)
- [`AWS::Pinpoint::PushTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-pushtemplate.html)
- [`AWS::Pinpoint::SMSChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-smschannel.html)
- [`AWS::Pinpoint::Segment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-segment.html)
- [`AWS::Pinpoint::SmsTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-smstemplate.html)
- [`AWS::Pinpoint::VoiceChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpoint-voicechannel.html)

</details>

<details>
<summary><strong>AWS::PinpointEmail</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PinpointEmail.html">halaman resmi service</a></summary>

- [`AWS::PinpointEmail::ConfigurationSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpointemail-configurationset.html)
- [`AWS::PinpointEmail::ConfigurationSetEventDestination`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpointemail-configurationseteventdestination.html)
- [`AWS::PinpointEmail::DedicatedIpPool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpointemail-dedicatedippool.html)
- [`AWS::PinpointEmail::Identity`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pinpointemail-identity.html)

</details>

<details>
<summary><strong>AWS::Pipes</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Pipes.html">halaman resmi service</a></summary>

- [`AWS::Pipes::Pipe`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pipes-pipe.html)

</details>

<details>
<summary><strong>AWS::Polly</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Polly.html">halaman resmi service</a></summary>

- [`AWS::Polly::Lexicon`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-polly-lexicon.html)

</details>

<details>
<summary><strong>AWS::PricingPlanManager</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_PricingPlanManager.html">halaman resmi service</a></summary>

- [`AWS::PricingPlanManager::Subscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-pricingplanmanager-subscription.html)

</details>

<details>
<summary><strong>AWS::Proton</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Proton.html">halaman resmi service</a></summary>

- [`AWS::Proton::EnvironmentAccountConnection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-proton-environmentaccountconnection.html)
- [`AWS::Proton::EnvironmentTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-proton-environmenttemplate.html)
- [`AWS::Proton::ServiceTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-proton-servicetemplate.html)

</details>

<details>
<summary><strong>AWS::QBusiness</strong> - 8 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_QBusiness.html">halaman resmi service</a></summary>

- [`AWS::QBusiness::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-qbusiness-application.html)
- [`AWS::QBusiness::DataAccessor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-qbusiness-dataaccessor.html)
- [`AWS::QBusiness::DataSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-qbusiness-datasource.html)
- [`AWS::QBusiness::Index`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-qbusiness-index.html)
- [`AWS::QBusiness::Permission`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-qbusiness-permission.html)
- [`AWS::QBusiness::Plugin`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-qbusiness-plugin.html)
- [`AWS::QBusiness::Retriever`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-qbusiness-retriever.html)
- [`AWS::QBusiness::WebExperience`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-qbusiness-webexperience.html)

</details>

<details>
<summary><strong>AWS::QLDB</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_QLDB.html">halaman resmi service</a></summary>

- [`AWS::QLDB::Ledger`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-qldb-ledger.html)
- [`AWS::QLDB::Stream`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-qldb-stream.html)

</details>

<details>
<summary><strong>AWS::QuickSight</strong> - 26 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_QuickSight.html">halaman resmi service</a></summary>

- [`AWS::QuickSight::Account`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-account.html)
- [`AWS::QuickSight::ActionConnector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-actionconnector.html)
- [`AWS::QuickSight::Agent`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-agent.html)
- [`AWS::QuickSight::Analysis`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-analysis.html)
- [`AWS::QuickSight::ApprovalPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-approvalpolicy.html)
- [`AWS::QuickSight::Assignment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-assignment.html)
- [`AWS::QuickSight::Brand`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-brand.html)
- [`AWS::QuickSight::CustomPermissions`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-custompermissions.html)
- [`AWS::QuickSight::Customization`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-customization.html)
- [`AWS::QuickSight::DLPSetting`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-dlpsetting.html)
- [`AWS::QuickSight::Dashboard`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-dashboard.html)
- [`AWS::QuickSight::DataSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-dataset.html)
- [`AWS::QuickSight::DataSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-datasource.html)
- [`AWS::QuickSight::Flow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-flow.html)
- [`AWS::QuickSight::Folder`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-folder.html)
- [`AWS::QuickSight::Group`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-group.html)
- [`AWS::QuickSight::KnowledgeBase`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-knowledgebase.html)
- [`AWS::QuickSight::LimitsProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-limitsprofile.html)
- [`AWS::QuickSight::OAuthClientApplication`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-oauthclientapplication.html)
- [`AWS::QuickSight::RefreshSchedule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-refreshschedule.html)
- [`AWS::QuickSight::Space`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-space.html)
- [`AWS::QuickSight::Template`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-template.html)
- [`AWS::QuickSight::Theme`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-theme.html)
- [`AWS::QuickSight::Topic`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-topic.html)
- [`AWS::QuickSight::TopicV2`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-topicv2.html)
- [`AWS::QuickSight::VPCConnection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-quicksight-vpcconnection.html)

</details>

<details>
<summary><strong>AWS::RAM</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RAM.html">halaman resmi service</a></summary>

- [`AWS::RAM::Permission`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ram-permission.html)
- [`AWS::RAM::PermissionAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ram-permissionassociation.html)
- [`AWS::RAM::PrincipalAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ram-principalassociation.html)
- [`AWS::RAM::ResourceAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ram-resourceassociation.html)
- [`AWS::RAM::ResourceShare`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ram-resourceshare.html)
- [`AWS::RAM::SourceAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ram-sourceassociation.html)

</details>

<details>
<summary><strong>AWS::Rbin</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Rbin.html">halaman resmi service</a></summary>

- [`AWS::Rbin::Rule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rbin-rule.html)

</details>

<details>
<summary><strong>AWS::RDS</strong> - 20 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RDS.html">halaman resmi service</a></summary>

- [`AWS::RDS::ClusterSnapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-clustersnapshot.html)
- [`AWS::RDS::CustomDBEngineVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-customdbengineversion.html)
- [`AWS::RDS::DBCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbcluster.html)
- [`AWS::RDS::DBClusterEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbclusterendpoint.html)
- [`AWS::RDS::DBClusterParameterGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbclusterparametergroup.html)
- [`AWS::RDS::DBInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbinstance.html)
- [`AWS::RDS::DBParameterGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbparametergroup.html)
- [`AWS::RDS::DBProxy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbproxy.html)
- [`AWS::RDS::DBProxyEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbproxyendpoint.html)
- [`AWS::RDS::DBProxyTargetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbproxytargetgroup.html)
- [`AWS::RDS::DBSecurityGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbsecuritygroup.html)
- [`AWS::RDS::DBSecurityGroupIngress`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbsecuritygroupingress.html)
- [`AWS::RDS::DBShardGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbshardgroup.html)
- [`AWS::RDS::DBSnapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbsnapshot.html)
- [`AWS::RDS::DBSubnetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbsubnetgroup.html)
- [`AWS::RDS::Deployment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-deployment.html)
- [`AWS::RDS::EventSubscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-eventsubscription.html)
- [`AWS::RDS::GlobalCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-globalcluster.html)
- [`AWS::RDS::Integration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-integration.html)
- [`AWS::RDS::OptionGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-optiongroup.html)

</details>

<details>
<summary><strong>AWS::Redshift</strong> - 16 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Redshift.html">halaman resmi service</a></summary>

- [`AWS::Redshift::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-cluster.html)
- [`AWS::Redshift::ClusterParameterGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-clusterparametergroup.html)
- [`AWS::Redshift::ClusterSecurityGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-clustersecuritygroup.html)
- [`AWS::Redshift::ClusterSecurityGroupIngress`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-clustersecuritygroupingress.html)
- [`AWS::Redshift::ClusterSubnetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-clustersubnetgroup.html)
- [`AWS::Redshift::EndpointAccess`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-endpointaccess.html)
- [`AWS::Redshift::EndpointAuthorization`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-endpointauthorization.html)
- [`AWS::Redshift::EventSubscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-eventsubscription.html)
- [`AWS::Redshift::Integration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-integration.html)
- [`AWS::Redshift::QEV2IdcApplication`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-qev2idcapplication.html)
- [`AWS::Redshift::RedshiftIdcApplication`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-redshiftidcapplication.html)
- [`AWS::Redshift::ScheduledAction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-scheduledaction.html)
- [`AWS::Redshift::Snapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-snapshot.html)
- [`AWS::Redshift::SnapshotCopyGrant`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-snapshotcopygrant.html)
- [`AWS::Redshift::SnapshotSchedule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-snapshotschedule.html)
- [`AWS::Redshift::UsageLimit`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshift-usagelimit.html)

</details>

<details>
<summary><strong>AWS::RedshiftServerless</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RedshiftServerless.html">halaman resmi service</a></summary>

- [`AWS::RedshiftServerless::ExpressConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshiftserverless-expressconfiguration.html)
- [`AWS::RedshiftServerless::Namespace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshiftserverless-namespace.html)
- [`AWS::RedshiftServerless::Snapshot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshiftserverless-snapshot.html)
- [`AWS::RedshiftServerless::Workgroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshiftserverless-workgroup.html)

</details>

<details>
<summary><strong>AWS::RefactorSpaces</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RefactorSpaces.html">halaman resmi service</a></summary>

- [`AWS::RefactorSpaces::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-refactorspaces-application.html)
- [`AWS::RefactorSpaces::Environment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-refactorspaces-environment.html)
- [`AWS::RefactorSpaces::Route`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-refactorspaces-route.html)
- [`AWS::RefactorSpaces::Service`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-refactorspaces-service.html)

</details>

<details>
<summary><strong>AWS::Rekognition</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Rekognition.html">halaman resmi service</a></summary>

- [`AWS::Rekognition::Collection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rekognition-collection.html)
- [`AWS::Rekognition::Dataset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rekognition-dataset.html)
- [`AWS::Rekognition::Project`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rekognition-project.html)
- [`AWS::Rekognition::StreamProcessor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rekognition-streamprocessor.html)

</details>

<details>
<summary><strong>AWS::ResilienceHub</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ResilienceHub.html">halaman resmi service</a></summary>

- [`AWS::ResilienceHub::App`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resiliencehub-app.html)
- [`AWS::ResilienceHub::ResiliencyPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resiliencehub-resiliencypolicy.html)

</details>

<details>
<summary><strong>AWS::ResilienceHubV2</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ResilienceHubV2.html">halaman resmi service</a></summary>

- [`AWS::ResilienceHubV2::Policy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resiliencehubv2-policy.html)
- [`AWS::ResilienceHubV2::Service`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resiliencehubv2-service.html)
- [`AWS::ResilienceHubV2::ServiceFunction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resiliencehubv2-servicefunction.html)
- [`AWS::ResilienceHubV2::System`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resiliencehubv2-system.html)
- [`AWS::ResilienceHubV2::TestTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resiliencehubv2-testtemplate.html)
- [`AWS::ResilienceHubV2::UserJourney`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resiliencehubv2-userjourney.html)

</details>

<details>
<summary><strong>AWS::ResourceExplorer2</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ResourceExplorer2.html">halaman resmi service</a></summary>

- [`AWS::ResourceExplorer2::DefaultViewAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resourceexplorer2-defaultviewassociation.html)
- [`AWS::ResourceExplorer2::Index`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resourceexplorer2-index.html)
- [`AWS::ResourceExplorer2::View`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resourceexplorer2-view.html)

</details>

<details>
<summary><strong>AWS::ResourceGroups</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ResourceGroups.html">halaman resmi service</a></summary>

- [`AWS::ResourceGroups::Group`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resourcegroups-group.html)
- [`AWS::ResourceGroups::TagSyncTask`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-resourcegroups-tagsynctask.html)

</details>

<details>
<summary><strong>AWS::RoboMaker</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RoboMaker.html">halaman resmi service</a></summary>

- [`AWS::RoboMaker::Fleet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-robomaker-fleet.html)
- [`AWS::RoboMaker::Robot`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-robomaker-robot.html)
- [`AWS::RoboMaker::RobotApplication`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-robomaker-robotapplication.html)
- [`AWS::RoboMaker::RobotApplicationVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-robomaker-robotapplicationversion.html)
- [`AWS::RoboMaker::SimulationApplication`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-robomaker-simulationapplication.html)
- [`AWS::RoboMaker::SimulationApplicationVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-robomaker-simulationapplicationversion.html)

</details>

<details>
<summary><strong>AWS::RolesAnywhere</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RolesAnywhere.html">halaman resmi service</a></summary>

- [`AWS::RolesAnywhere::CRL`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rolesanywhere-crl.html)
- [`AWS::RolesAnywhere::Profile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rolesanywhere-profile.html)
- [`AWS::RolesAnywhere::TrustAnchor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rolesanywhere-trustanchor.html)

</details>

<details>
<summary><strong>AWS::Route53</strong> - 13 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53.html">halaman resmi service</a></summary>

- [`AWS::Route53::CidrCollection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-cidrcollection.html)
- [`AWS::Route53::DNSSEC`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-dnssec.html)
- [`AWS::Route53::DelegationSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-delegationset.html)
- [`AWS::Route53::HealthCheck`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-healthcheck.html)
- [`AWS::Route53::HealthCheckSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-healthchecksource.html)
- [`AWS::Route53::HostedZone`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-hostedzone.html)
- [`AWS::Route53::KeySigningKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-keysigningkey.html)
- [`AWS::Route53::QueryLoggingConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-queryloggingconfig.html)
- [`AWS::Route53::RecordSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-recordset.html)
- [`AWS::Route53::RecordSetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-recordsetgroup.html)
- [`AWS::Route53::RecordSetProtection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-recordsetprotection.html)
- [`AWS::Route53::TrafficPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-trafficpolicy.html)
- [`AWS::Route53::TrafficPolicyInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53-trafficpolicyinstance.html)

</details>

<details>
<summary><strong>AWS::Route53GlobalResolver</strong> - 8 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53GlobalResolver.html">halaman resmi service</a></summary>

- [`AWS::Route53GlobalResolver::AccessSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53globalresolver-accesssource.html)
- [`AWS::Route53GlobalResolver::AccessToken`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53globalresolver-accesstoken.html)
- [`AWS::Route53GlobalResolver::CoreNetworkEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53globalresolver-corenetworkendpoint.html)
- [`AWS::Route53GlobalResolver::DnsView`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53globalresolver-dnsview.html)
- [`AWS::Route53GlobalResolver::FirewallDomainList`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53globalresolver-firewalldomainlist.html)
- [`AWS::Route53GlobalResolver::FirewallRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53globalresolver-firewallrule.html)
- [`AWS::Route53GlobalResolver::GlobalResolver`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53globalresolver-globalresolver.html)
- [`AWS::Route53GlobalResolver::HostedZoneAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53globalresolver-hostedzoneassociation.html)

</details>

<details>
<summary><strong>AWS::Route53Profiles</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53Profiles.html">halaman resmi service</a></summary>

- [`AWS::Route53Profiles::Profile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53profiles-profile.html)
- [`AWS::Route53Profiles::ProfileAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53profiles-profileassociation.html)
- [`AWS::Route53Profiles::ProfileResourceAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53profiles-profileresourceassociation.html)

</details>

<details>
<summary><strong>AWS::Route53RecoveryControl</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53RecoveryControl.html">halaman resmi service</a></summary>

- [`AWS::Route53RecoveryControl::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53recoverycontrol-cluster.html)
- [`AWS::Route53RecoveryControl::ControlPanel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53recoverycontrol-controlpanel.html)
- [`AWS::Route53RecoveryControl::RoutingControl`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53recoverycontrol-routingcontrol.html)
- [`AWS::Route53RecoveryControl::SafetyRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53recoverycontrol-safetyrule.html)

</details>

<details>
<summary><strong>AWS::Route53RecoveryReadiness</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53RecoveryReadiness.html">halaman resmi service</a></summary>

- [`AWS::Route53RecoveryReadiness::Cell`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53recoveryreadiness-cell.html)
- [`AWS::Route53RecoveryReadiness::ReadinessCheck`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53recoveryreadiness-readinesscheck.html)
- [`AWS::Route53RecoveryReadiness::RecoveryGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53recoveryreadiness-recoverygroup.html)
- [`AWS::Route53RecoveryReadiness::ResourceSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53recoveryreadiness-resourceset.html)

</details>

<details>
<summary><strong>AWS::Route53Resolver</strong> - 12 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Route53Resolver.html">halaman resmi service</a></summary>

- [`AWS::Route53Resolver::FirewallConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-firewallconfig.html)
- [`AWS::Route53Resolver::FirewallDomainList`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-firewalldomainlist.html)
- [`AWS::Route53Resolver::FirewallRuleGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-firewallrulegroup.html)
- [`AWS::Route53Resolver::FirewallRuleGroupAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-firewallrulegroupassociation.html)
- [`AWS::Route53Resolver::OutpostResolver`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-outpostresolver.html)
- [`AWS::Route53Resolver::ResolverConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-resolverconfig.html)
- [`AWS::Route53Resolver::ResolverDNSSECConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-resolverdnssecconfig.html)
- [`AWS::Route53Resolver::ResolverEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-resolverendpoint.html)
- [`AWS::Route53Resolver::ResolverQueryLoggingConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-resolverqueryloggingconfig.html)
- [`AWS::Route53Resolver::ResolverQueryLoggingConfigAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-resolverqueryloggingconfigassociation.html)
- [`AWS::Route53Resolver::ResolverRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-resolverrule.html)
- [`AWS::Route53Resolver::ResolverRuleAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-route53resolver-resolverruleassociation.html)

</details>

<details>
<summary><strong>AWS::RTBFabric</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RTBFabric.html">halaman resmi service</a></summary>

- [`AWS::RTBFabric::InboundExternalLink`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rtbfabric-inboundexternallink.html)
- [`AWS::RTBFabric::Link`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rtbfabric-link.html)
- [`AWS::RTBFabric::LinkRoutingRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rtbfabric-linkroutingrule.html)
- [`AWS::RTBFabric::OutboundExternalLink`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rtbfabric-outboundexternallink.html)
- [`AWS::RTBFabric::RequesterGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rtbfabric-requestergateway.html)
- [`AWS::RTBFabric::ResponderGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rtbfabric-respondergateway.html)

</details>

<details>
<summary><strong>AWS::RUM</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_RUM.html">halaman resmi service</a></summary>

- [`AWS::RUM::AppMonitor`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rum-appmonitor.html)

</details>

<details>
<summary><strong>AWS::S3</strong> - 10 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3.html">halaman resmi service</a></summary>

- [`AWS::S3::AccessGrant`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-accessgrant.html)
- [`AWS::S3::AccessGrantsInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-accessgrantsinstance.html)
- [`AWS::S3::AccessGrantsLocation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-accessgrantslocation.html)
- [`AWS::S3::AccessPoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-accesspoint.html)
- [`AWS::S3::Bucket`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-bucket.html)
- [`AWS::S3::BucketPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-bucketpolicy.html)
- [`AWS::S3::MultiRegionAccessPoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-multiregionaccesspoint.html)
- [`AWS::S3::MultiRegionAccessPointPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-multiregionaccesspointpolicy.html)
- [`AWS::S3::StorageLens`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-storagelens.html)
- [`AWS::S3::StorageLensGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-storagelensgroup.html)

</details>

<details>
<summary><strong>AWS::S3Express</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3Express.html">halaman resmi service</a></summary>

- [`AWS::S3Express::AccessPoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3express-accesspoint.html)
- [`AWS::S3Express::BucketPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3express-bucketpolicy.html)
- [`AWS::S3Express::DirectoryBucket`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3express-directorybucket.html)

</details>

<details>
<summary><strong>AWS::S3Files</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3Files.html">halaman resmi service</a></summary>

- [`AWS::S3Files::AccessPoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3files-accesspoint.html)
- [`AWS::S3Files::FileSystem`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3files-filesystem.html)
- [`AWS::S3Files::FileSystemPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3files-filesystempolicy.html)
- [`AWS::S3Files::MountTarget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3files-mounttarget.html)

</details>

<details>
<summary><strong>AWS::S3ObjectLambda</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3ObjectLambda.html">halaman resmi service</a></summary>

- [`AWS::S3ObjectLambda::AccessPoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3objectlambda-accesspoint.html)
- [`AWS::S3ObjectLambda::AccessPointPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3objectlambda-accesspointpolicy.html)

</details>

<details>
<summary><strong>AWS::S3Outposts</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3Outposts.html">halaman resmi service</a></summary>

- [`AWS::S3Outposts::AccessPoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3outposts-accesspoint.html)
- [`AWS::S3Outposts::Bucket`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3outposts-bucket.html)
- [`AWS::S3Outposts::BucketPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3outposts-bucketpolicy.html)
- [`AWS::S3Outposts::Endpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3outposts-endpoint.html)

</details>

<details>
<summary><strong>AWS::S3Tables</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3Tables.html">halaman resmi service</a></summary>

- [`AWS::S3Tables::Namespace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3tables-namespace.html)
- [`AWS::S3Tables::StorageLens`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3tables-storagelens.html)
- [`AWS::S3Tables::Table`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3tables-table.html)
- [`AWS::S3Tables::TableBucket`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3tables-tablebucket.html)
- [`AWS::S3Tables::TableBucketPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3tables-tablebucketpolicy.html)
- [`AWS::S3Tables::TablePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3tables-tablepolicy.html)

</details>

<details>
<summary><strong>AWS::S3Vectors</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_S3Vectors.html">halaman resmi service</a></summary>

- [`AWS::S3Vectors::Index`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3vectors-index.html)
- [`AWS::S3Vectors::VectorBucket`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3vectors-vectorbucket.html)
- [`AWS::S3Vectors::VectorBucketPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3vectors-vectorbucketpolicy.html)

</details>

<details>
<summary><strong>AWS::SageMaker</strong> - 52 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SageMaker.html">halaman resmi service</a></summary>

- [`AWS::SageMaker::AIWorkloadConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-aiworkloadconfig.html)
- [`AWS::SageMaker::Action`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-action.html)
- [`AWS::SageMaker::Algorithm`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-algorithm.html)
- [`AWS::SageMaker::App`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-app.html)
- [`AWS::SageMaker::AppImageConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-appimageconfig.html)
- [`AWS::SageMaker::Artifact`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-artifact.html)
- [`AWS::SageMaker::Cluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-cluster.html)
- [`AWS::SageMaker::ClusterSchedulerConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-clusterschedulerconfig.html)
- [`AWS::SageMaker::CodeRepository`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-coderepository.html)
- [`AWS::SageMaker::ComputeQuota`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-computequota.html)
- [`AWS::SageMaker::Context`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-context.html)
- [`AWS::SageMaker::DataQualityJobDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-dataqualityjobdefinition.html)
- [`AWS::SageMaker::Device`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-device.html)
- [`AWS::SageMaker::DeviceFleet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-devicefleet.html)
- [`AWS::SageMaker::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-domain.html)
- [`AWS::SageMaker::Endpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-endpoint.html)
- [`AWS::SageMaker::EndpointConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-endpointconfig.html)
- [`AWS::SageMaker::EndpointPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-endpointpolicy.html)
- [`AWS::SageMaker::Experiment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-experiment.html)
- [`AWS::SageMaker::ExperimentTrialComponent`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-experimenttrialcomponent.html)
- [`AWS::SageMaker::Extension`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-extension.html)
- [`AWS::SageMaker::FeatureGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-featuregroup.html)
- [`AWS::SageMaker::Hub`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-hub.html)
- [`AWS::SageMaker::HumanTaskUi`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-humantaskui.html)
- [`AWS::SageMaker::HyperParameterTuningJob`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-hyperparametertuningjob.html)
- [`AWS::SageMaker::Image`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-image.html)
- [`AWS::SageMaker::ImageVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-imageversion.html)
- [`AWS::SageMaker::InferenceComponent`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-inferencecomponent.html)
- [`AWS::SageMaker::InferenceExperiment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-inferenceexperiment.html)
- [`AWS::SageMaker::InferenceRouter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-inferencerouter.html)
- [`AWS::SageMaker::MlflowApp`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-mlflowapp.html)
- [`AWS::SageMaker::MlflowTrackingServer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-mlflowtrackingserver.html)
- [`AWS::SageMaker::Model`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-model.html)
- [`AWS::SageMaker::ModelBiasJobDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-modelbiasjobdefinition.html)
- [`AWS::SageMaker::ModelCard`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-modelcard.html)
- [`AWS::SageMaker::ModelExplainabilityJobDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-modelexplainabilityjobdefinition.html)
- [`AWS::SageMaker::ModelPackage`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-modelpackage.html)
- [`AWS::SageMaker::ModelPackageGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-modelpackagegroup.html)
- [`AWS::SageMaker::ModelQualityJobDefinition`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-modelqualityjobdefinition.html)
- [`AWS::SageMaker::MonitoringSchedule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-monitoringschedule.html)
- [`AWS::SageMaker::NotebookInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-notebookinstance.html)
- [`AWS::SageMaker::NotebookInstanceLifecycleConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-notebookinstancelifecycleconfig.html)
- [`AWS::SageMaker::PartnerApp`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-partnerapp.html)
- [`AWS::SageMaker::Pipeline`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-pipeline.html)
- [`AWS::SageMaker::ProcessingJob`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-processingjob.html)
- [`AWS::SageMaker::Project`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-project.html)
- [`AWS::SageMaker::Space`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-space.html)
- [`AWS::SageMaker::StudioLifecycleConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-studiolifecycleconfig.html)
- [`AWS::SageMaker::TrialComponent`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-trialcomponent.html)
- [`AWS::SageMaker::UserProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-userprofile.html)
- [`AWS::SageMaker::Workforce`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-workforce.html)
- [`AWS::SageMaker::Workteam`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-workteam.html)

</details>

<details>
<summary><strong>AWS::Scheduler</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Scheduler.html">halaman resmi service</a></summary>

- [`AWS::Scheduler::Schedule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-scheduler-schedule.html)
- [`AWS::Scheduler::ScheduleGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-scheduler-schedulegroup.html)

</details>

<details>
<summary><strong>AWS::SCN</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SCN.html">halaman resmi service</a></summary>

- [`AWS::SCN::DataIntegrationFlow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-scn-dataintegrationflow.html)
- [`AWS::SCN::Dataset`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-scn-dataset.html)
- [`AWS::SCN::Instance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-scn-instance.html)
- [`AWS::SCN::Namespace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-scn-namespace.html)

</details>

<details>
<summary><strong>AWS::SDB</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SDB.html">halaman resmi service</a></summary>

- [`AWS::SDB::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sdb-domain.html)

</details>

<details>
<summary><strong>AWS::SecretsManager</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SecretsManager.html">halaman resmi service</a></summary>

- [`AWS::SecretsManager::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-secretsmanager-resourcepolicy.html)
- [`AWS::SecretsManager::RotationSchedule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-secretsmanager-rotationschedule.html)
- [`AWS::SecretsManager::Secret`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-secretsmanager-secret.html)
- [`AWS::SecretsManager::SecretTargetAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-secretsmanager-secrettargetattachment.html)

</details>

<details>
<summary><strong>AWS::SecurityAgent</strong> - 8 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SecurityAgent.html">halaman resmi service</a></summary>

- [`AWS::SecurityAgent::AgentSpace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityagent-agentspace.html)
- [`AWS::SecurityAgent::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityagent-application.html)
- [`AWS::SecurityAgent::Artifact`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityagent-artifact.html)
- [`AWS::SecurityAgent::Integration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityagent-integration.html)
- [`AWS::SecurityAgent::Pentest`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityagent-pentest.html)
- [`AWS::SecurityAgent::PrivateConnection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityagent-privateconnection.html)
- [`AWS::SecurityAgent::SecurityRequirementPack`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityagent-securityrequirementpack.html)
- [`AWS::SecurityAgent::TargetDomain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityagent-targetdomain.html)

</details>

<details>
<summary><strong>AWS::SecurityHub</strong> - 17 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SecurityHub.html">halaman resmi service</a></summary>

- [`AWS::SecurityHub::ActionTarget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-actiontarget.html)
- [`AWS::SecurityHub::AggregatorV2`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-aggregatorv2.html)
- [`AWS::SecurityHub::AutomationRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-automationrule.html)
- [`AWS::SecurityHub::AutomationRuleV2`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-automationrulev2.html)
- [`AWS::SecurityHub::ConfigurationPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-configurationpolicy.html)
- [`AWS::SecurityHub::Connector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-connector.html)
- [`AWS::SecurityHub::ConnectorV2`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-connectorv2.html)
- [`AWS::SecurityHub::DelegatedAdmin`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-delegatedadmin.html)
- [`AWS::SecurityHub::FindingAggregator`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-findingaggregator.html)
- [`AWS::SecurityHub::Hub`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-hub.html)
- [`AWS::SecurityHub::HubV2`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-hubv2.html)
- [`AWS::SecurityHub::Insight`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-insight.html)
- [`AWS::SecurityHub::OrganizationConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-organizationconfiguration.html)
- [`AWS::SecurityHub::PolicyAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-policyassociation.html)
- [`AWS::SecurityHub::ProductSubscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-productsubscription.html)
- [`AWS::SecurityHub::SecurityControl`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-securitycontrol.html)
- [`AWS::SecurityHub::Standard`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securityhub-standard.html)

</details>

<details>
<summary><strong>AWS::SecurityLake</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SecurityLake.html">halaman resmi service</a></summary>

- [`AWS::SecurityLake::AwsLogSource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securitylake-awslogsource.html)
- [`AWS::SecurityLake::DataLake`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securitylake-datalake.html)
- [`AWS::SecurityLake::Subscriber`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securitylake-subscriber.html)
- [`AWS::SecurityLake::SubscriberNotification`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-securitylake-subscribernotification.html)

</details>

<details>
<summary><strong>AWS::Serverless</strong> - 14 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Serverless.html">halaman resmi service</a></summary>

- [`AWS::Serverless::Api`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-api.html)
- [`AWS::Serverless::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-application.html)
- [`AWS::Serverless::CapacityProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-capacityprovider.html)
- [`AWS::Serverless::Connector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-connector.html)
- [`AWS::Serverless::Function`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-function.html)
- [`AWS::Serverless::GraphQLApi`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-graphqlapi.html)
- [`AWS::Serverless::HttpApi`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-httpapi.html)
- [`AWS::Serverless::LayerVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-layerversion.html)
- [`AWS::Serverless::MicrovmImage`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-microvmimage.html)
- [`AWS::Serverless::NetworkConnector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-networkconnector.html)
- [`AWS::Serverless::SimpleTable`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-simpletable.html)
- [`AWS::Serverless::StateMachine`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-statemachine.html)
- [`AWS::Serverless::WebFunction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-webfunction.html)
- [`AWS::Serverless::WebSocketApi`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverless-websocketapi.html)

</details>

<details>
<summary><strong>AWS::ServerlessRepo</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ServerlessRepo.html">halaman resmi service</a></summary>

- [`AWS::ServerlessRepo::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-serverlessrepo-application.html)

</details>

<details>
<summary><strong>AWS::ServiceCatalog</strong> - 16 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ServiceCatalog.html">halaman resmi service</a></summary>

- [`AWS::ServiceCatalog::AcceptedPortfolioShare`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-acceptedportfolioshare.html)
- [`AWS::ServiceCatalog::CloudFormationProduct`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-cloudformationproduct.html)
- [`AWS::ServiceCatalog::CloudFormationProvisionedProduct`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-cloudformationprovisionedproduct.html)
- [`AWS::ServiceCatalog::LaunchNotificationConstraint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-launchnotificationconstraint.html)
- [`AWS::ServiceCatalog::LaunchRoleConstraint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-launchroleconstraint.html)
- [`AWS::ServiceCatalog::LaunchTemplateConstraint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-launchtemplateconstraint.html)
- [`AWS::ServiceCatalog::Portfolio`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-portfolio.html)
- [`AWS::ServiceCatalog::PortfolioPrincipalAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-portfolioprincipalassociation.html)
- [`AWS::ServiceCatalog::PortfolioProductAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-portfolioproductassociation.html)
- [`AWS::ServiceCatalog::PortfolioShare`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-portfolioshare.html)
- [`AWS::ServiceCatalog::ResourceUpdateConstraint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-resourceupdateconstraint.html)
- [`AWS::ServiceCatalog::ServiceAction`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-serviceaction.html)
- [`AWS::ServiceCatalog::ServiceActionAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-serviceactionassociation.html)
- [`AWS::ServiceCatalog::StackSetConstraint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-stacksetconstraint.html)
- [`AWS::ServiceCatalog::TagOption`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-tagoption.html)
- [`AWS::ServiceCatalog::TagOptionAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalog-tagoptionassociation.html)

</details>

<details>
<summary><strong>AWS::ServiceCatalogAppRegistry</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ServiceCatalogAppRegistry.html">halaman resmi service</a></summary>

- [`AWS::ServiceCatalogAppRegistry::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalogappregistry-application.html)
- [`AWS::ServiceCatalogAppRegistry::AttributeGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalogappregistry-attributegroup.html)
- [`AWS::ServiceCatalogAppRegistry::AttributeGroupAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalogappregistry-attributegroupassociation.html)
- [`AWS::ServiceCatalogAppRegistry::ResourceAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicecatalogappregistry-resourceassociation.html)

</details>

<details>
<summary><strong>AWS::ServiceDiscovery</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_ServiceDiscovery.html">halaman resmi service</a></summary>

- [`AWS::ServiceDiscovery::HttpNamespace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicediscovery-httpnamespace.html)
- [`AWS::ServiceDiscovery::Instance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicediscovery-instance.html)
- [`AWS::ServiceDiscovery::PrivateDnsNamespace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicediscovery-privatednsnamespace.html)
- [`AWS::ServiceDiscovery::PublicDnsNamespace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicediscovery-publicdnsnamespace.html)
- [`AWS::ServiceDiscovery::Service`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-servicediscovery-service.html)

</details>

<details>
<summary><strong>AWS::SES</strong> - 22 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SES.html">halaman resmi service</a></summary>

- [`AWS::SES::ConfigurationSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-configurationset.html)
- [`AWS::SES::ConfigurationSetEventDestination`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-configurationseteventdestination.html)
- [`AWS::SES::ContactList`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-contactlist.html)
- [`AWS::SES::CustomVerificationEmailTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-customverificationemailtemplate.html)
- [`AWS::SES::DedicatedIpPool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-dedicatedippool.html)
- [`AWS::SES::EmailIdentity`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-emailidentity.html)
- [`AWS::SES::EmailIdentityCertificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-emailidentitycertificate.html)
- [`AWS::SES::MailManagerAddonInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-mailmanageraddoninstance.html)
- [`AWS::SES::MailManagerAddonSubscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-mailmanageraddonsubscription.html)
- [`AWS::SES::MailManagerAddressList`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-mailmanageraddresslist.html)
- [`AWS::SES::MailManagerArchive`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-mailmanagerarchive.html)
- [`AWS::SES::MailManagerIngressPoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-mailmanageringresspoint.html)
- [`AWS::SES::MailManagerRelay`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-mailmanagerrelay.html)
- [`AWS::SES::MailManagerRuleSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-mailmanagerruleset.html)
- [`AWS::SES::MailManagerTrafficPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-mailmanagertrafficpolicy.html)
- [`AWS::SES::MultiRegionEndpoint`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-multiregionendpoint.html)
- [`AWS::SES::ReceiptFilter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-receiptfilter.html)
- [`AWS::SES::ReceiptRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-receiptrule.html)
- [`AWS::SES::ReceiptRuleSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-receiptruleset.html)
- [`AWS::SES::Template`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-template.html)
- [`AWS::SES::Tenant`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-tenant.html)
- [`AWS::SES::VdmAttributes`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ses-vdmattributes.html)

</details>

<details>
<summary><strong>AWS::Shield</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Shield.html">halaman resmi service</a></summary>

- [`AWS::Shield::DRTAccess`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-shield-drtaccess.html)
- [`AWS::Shield::ProactiveEngagement`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-shield-proactiveengagement.html)
- [`AWS::Shield::Protection`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-shield-protection.html)
- [`AWS::Shield::ProtectionGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-shield-protectiongroup.html)

</details>

<details>
<summary><strong>AWS::Signer</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Signer.html">halaman resmi service</a></summary>

- [`AWS::Signer::ProfilePermission`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-signer-profilepermission.html)
- [`AWS::Signer::SigningProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-signer-signingprofile.html)

</details>

<details>
<summary><strong>AWS::SimSpaceWeaver</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SimSpaceWeaver.html">halaman resmi service</a></summary>

- [`AWS::SimSpaceWeaver::Simulation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-simspaceweaver-simulation.html)

</details>

<details>
<summary><strong>AWS::SMSVOICE</strong> - 12 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SMSVOICE.html">halaman resmi service</a></summary>

- [`AWS::SMSVOICE::ConfigurationSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-configurationset.html)
- [`AWS::SMSVOICE::NotifyConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-notifyconfiguration.html)
- [`AWS::SMSVOICE::OptOutList`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-optoutlist.html)
- [`AWS::SMSVOICE::PhoneNumber`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-phonenumber.html)
- [`AWS::SMSVOICE::Pool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-pool.html)
- [`AWS::SMSVOICE::ProtectConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-protectconfiguration.html)
- [`AWS::SMSVOICE::RcsAgent`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-rcsagent.html)
- [`AWS::SMSVOICE::Registration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-registration.html)
- [`AWS::SMSVOICE::RegistrationAttachment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-registrationattachment.html)
- [`AWS::SMSVOICE::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-resourcepolicy.html)
- [`AWS::SMSVOICE::SenderId`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-senderid.html)
- [`AWS::SMSVOICE::VerifiedDestinationNumber`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-smsvoice-verifieddestinationnumber.html)

</details>

<details>
<summary><strong>AWS::SNS</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SNS.html">halaman resmi service</a></summary>

- [`AWS::SNS::Subscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sns-subscription.html)
- [`AWS::SNS::Topic`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sns-topic.html)
- [`AWS::SNS::TopicInlinePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sns-topicinlinepolicy.html)
- [`AWS::SNS::TopicPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sns-topicpolicy.html)

</details>

<details>
<summary><strong>AWS::SQS</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SQS.html">halaman resmi service</a></summary>

- [`AWS::SQS::Queue`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sqs-queue.html)
- [`AWS::SQS::QueueInlinePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sqs-queueinlinepolicy.html)
- [`AWS::SQS::QueuePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sqs-queuepolicy.html)

</details>

<details>
<summary><strong>AWS::SSM</strong> - 13 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSM.html">halaman resmi service</a></summary>

- [`AWS::SSM::Association`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-association.html)
- [`AWS::SSM::CloudConnector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-cloudconnector.html)
- [`AWS::SSM::DefaultHostManagementConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-defaulthostmanagementconfiguration.html)
- [`AWS::SSM::Document`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-document.html)
- [`AWS::SSM::MaintenanceWindow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-maintenancewindow.html)
- [`AWS::SSM::MaintenanceWindowTarget`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-maintenancewindowtarget.html)
- [`AWS::SSM::MaintenanceWindowTask`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-maintenancewindowtask.html)
- [`AWS::SSM::OpsItem`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-opsitem.html)
- [`AWS::SSM::Parameter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-parameter.html)
- [`AWS::SSM::PatchBaseline`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-patchbaseline.html)
- [`AWS::SSM::ResourceDataSync`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-resourcedatasync.html)
- [`AWS::SSM::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-resourcepolicy.html)
- [`AWS::SSM::ServiceSetting`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssm-servicesetting.html)

</details>

<details>
<summary><strong>AWS::SSMContacts</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSMContacts.html">halaman resmi service</a></summary>

- [`AWS::SSMContacts::Contact`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssmcontacts-contact.html)
- [`AWS::SSMContacts::ContactChannel`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssmcontacts-contactchannel.html)
- [`AWS::SSMContacts::Plan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssmcontacts-plan.html)
- [`AWS::SSMContacts::Rotation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssmcontacts-rotation.html)

</details>

<details>
<summary><strong>AWS::SSMGuiConnect</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSMGuiConnect.html">halaman resmi service</a></summary>

- [`AWS::SSMGuiConnect::Preferences`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssmguiconnect-preferences.html)

</details>

<details>
<summary><strong>AWS::SSMIncidents</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSMIncidents.html">halaman resmi service</a></summary>

- [`AWS::SSMIncidents::ReplicationSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssmincidents-replicationset.html)
- [`AWS::SSMIncidents::ResponsePlan`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssmincidents-responseplan.html)

</details>

<details>
<summary><strong>AWS::SSMQuickSetup</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSMQuickSetup.html">halaman resmi service</a></summary>

- [`AWS::SSMQuickSetup::ConfigurationManager`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssmquicksetup-configurationmanager.html)
- [`AWS::SSMQuickSetup::LifecycleAutomation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-ssmquicksetup-lifecycleautomation.html)

</details>

<details>
<summary><strong>AWS::SSO</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SSO.html">halaman resmi service</a></summary>

- [`AWS::SSO::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sso-application.html)
- [`AWS::SSO::ApplicationAssignment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sso-applicationassignment.html)
- [`AWS::SSO::Assignment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sso-assignment.html)
- [`AWS::SSO::Instance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sso-instance.html)
- [`AWS::SSO::InstanceAccessControlAttributeConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sso-instanceaccesscontrolattributeconfiguration.html)
- [`AWS::SSO::PermissionSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sso-permissionset.html)
- [`AWS::SSO::TrustedTokenIssuer`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sso-trustedtokenissuer.html)

</details>

<details>
<summary><strong>AWS::StepFunctions</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_StepFunctions.html">halaman resmi service</a></summary>

- [`AWS::StepFunctions::Activity`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-stepfunctions-activity.html)
- [`AWS::StepFunctions::StateMachine`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-stepfunctions-statemachine.html)
- [`AWS::StepFunctions::StateMachineAlias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-stepfunctions-statemachinealias.html)
- [`AWS::StepFunctions::StateMachineVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-stepfunctions-statemachineversion.html)

</details>

<details>
<summary><strong>AWS::StorageGateway</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_StorageGateway.html">halaman resmi service</a></summary>

- [`AWS::StorageGateway::NFSFileShare`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-storagegateway-nfsfileshare.html)
- [`AWS::StorageGateway::SMBFileShare`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-storagegateway-smbfileshare.html)
- [`AWS::StorageGateway::Tape`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-storagegateway-tape.html)
- [`AWS::StorageGateway::TapePool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-storagegateway-tapepool.html)
- [`AWS::StorageGateway::Volume`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-storagegateway-volume.html)

</details>

<details>
<summary><strong>AWS::SupportApp</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SupportApp.html">halaman resmi service</a></summary>

- [`AWS::SupportApp::AccountAlias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-supportapp-accountalias.html)
- [`AWS::SupportApp::SlackChannelConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-supportapp-slackchannelconfiguration.html)
- [`AWS::SupportApp::SlackWorkspaceConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-supportapp-slackworkspaceconfiguration.html)

</details>

<details>
<summary><strong>AWS::SupportAuthZ</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SupportAuthZ.html">halaman resmi service</a></summary>

- [`AWS::SupportAuthZ::SupportPermit`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-supportauthz-supportpermit.html)

</details>

<details>
<summary><strong>AWS::Synthetics</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Synthetics.html">halaman resmi service</a></summary>

- [`AWS::Synthetics::Canary`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-synthetics-canary.html)
- [`AWS::Synthetics::Group`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-synthetics-group.html)

</details>

<details>
<summary><strong>AWS::SystemsManagerSAP</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_SystemsManagerSAP.html">halaman resmi service</a></summary>

- [`AWS::SystemsManagerSAP::Application`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-systemsmanagersap-application.html)

</details>

<details>
<summary><strong>AWS::Textract</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Textract.html">halaman resmi service</a></summary>

- [`AWS::Textract::Adapter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-textract-adapter.html)

</details>

<details>
<summary><strong>AWS::Timestream</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Timestream.html">halaman resmi service</a></summary>

- [`AWS::Timestream::Database`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-timestream-database.html)
- [`AWS::Timestream::InfluxDBBackup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-timestream-influxdbbackup.html)
- [`AWS::Timestream::InfluxDBCluster`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-timestream-influxdbcluster.html)
- [`AWS::Timestream::InfluxDBInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-timestream-influxdbinstance.html)
- [`AWS::Timestream::ScheduledQuery`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-timestream-scheduledquery.html)
- [`AWS::Timestream::Table`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-timestream-table.html)

</details>

<details>
<summary><strong>AWS::Transcribe</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Transcribe.html">halaman resmi service</a></summary>

- [`AWS::Transcribe::CallAnalyticsCategory`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transcribe-callanalyticscategory.html)
- [`AWS::Transcribe::MedicalVocabulary`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transcribe-medicalvocabulary.html)
- [`AWS::Transcribe::Vocabulary`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transcribe-vocabulary.html)
- [`AWS::Transcribe::VocabularyFilter`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transcribe-vocabularyfilter.html)

</details>

<details>
<summary><strong>AWS::Transfer</strong> - 9 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Transfer.html">halaman resmi service</a></summary>

- [`AWS::Transfer::Agreement`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transfer-agreement.html)
- [`AWS::Transfer::Certificate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transfer-certificate.html)
- [`AWS::Transfer::Connector`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transfer-connector.html)
- [`AWS::Transfer::HostKey`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transfer-hostkey.html)
- [`AWS::Transfer::Profile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transfer-profile.html)
- [`AWS::Transfer::Server`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transfer-server.html)
- [`AWS::Transfer::User`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transfer-user.html)
- [`AWS::Transfer::WebApp`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transfer-webapp.html)
- [`AWS::Transfer::Workflow`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-transfer-workflow.html)

</details>

<details>
<summary><strong>AWS::Translate</strong> - 2 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Translate.html">halaman resmi service</a></summary>

- [`AWS::Translate::ParallelData`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-translate-paralleldata.html)
- [`AWS::Translate::Terminology`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-translate-terminology.html)

</details>

<details>
<summary><strong>AWS::UXC</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_UXC.html">halaman resmi service</a></summary>

- [`AWS::UXC::AccountCustomization`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-uxc-accountcustomization.html)

</details>

<details>
<summary><strong>AWS::VerifiedPermissions</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_VerifiedPermissions.html">halaman resmi service</a></summary>

- [`AWS::VerifiedPermissions::IdentitySource`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-verifiedpermissions-identitysource.html)
- [`AWS::VerifiedPermissions::Policy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-verifiedpermissions-policy.html)
- [`AWS::VerifiedPermissions::PolicyStore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-verifiedpermissions-policystore.html)
- [`AWS::VerifiedPermissions::PolicyStoreAlias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-verifiedpermissions-policystorealias.html)
- [`AWS::VerifiedPermissions::PolicyTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-verifiedpermissions-policytemplate.html)

</details>

<details>
<summary><strong>AWS::VoiceID</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_VoiceID.html">halaman resmi service</a></summary>

- [`AWS::VoiceID::Domain`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-voiceid-domain.html)

</details>

<details>
<summary><strong>AWS::VpcLattice</strong> - 14 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_VpcLattice.html">halaman resmi service</a></summary>

- [`AWS::VpcLattice::AccessLogSubscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-accesslogsubscription.html)
- [`AWS::VpcLattice::AuthPolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-authpolicy.html)
- [`AWS::VpcLattice::DomainVerification`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-domainverification.html)
- [`AWS::VpcLattice::Listener`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-listener.html)
- [`AWS::VpcLattice::ResourceConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-resourceconfiguration.html)
- [`AWS::VpcLattice::ResourceGateway`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-resourcegateway.html)
- [`AWS::VpcLattice::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-resourcepolicy.html)
- [`AWS::VpcLattice::Rule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-rule.html)
- [`AWS::VpcLattice::Service`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-service.html)
- [`AWS::VpcLattice::ServiceNetwork`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-servicenetwork.html)
- [`AWS::VpcLattice::ServiceNetworkResourceAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-servicenetworkresourceassociation.html)
- [`AWS::VpcLattice::ServiceNetworkServiceAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-servicenetworkserviceassociation.html)
- [`AWS::VpcLattice::ServiceNetworkVpcAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-servicenetworkvpcassociation.html)
- [`AWS::VpcLattice::TargetGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-vpclattice-targetgroup.html)

</details>

<details>
<summary><strong>AWS::WAF</strong> - 7 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WAF.html">halaman resmi service</a></summary>

- [`AWS::WAF::ByteMatchSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-waf-bytematchset.html)
- [`AWS::WAF::IPSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-waf-ipset.html)
- [`AWS::WAF::Rule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-waf-rule.html)
- [`AWS::WAF::SizeConstraintSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-waf-sizeconstraintset.html)
- [`AWS::WAF::SqlInjectionMatchSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-waf-sqlinjectionmatchset.html)
- [`AWS::WAF::WebACL`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-waf-webacl.html)
- [`AWS::WAF::XssMatchSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-waf-xssmatchset.html)

</details>

<details>
<summary><strong>AWS::WAFRegional</strong> - 11 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WAFRegional.html">halaman resmi service</a></summary>

- [`AWS::WAFRegional::ByteMatchSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafregional-bytematchset.html)
- [`AWS::WAFRegional::GeoMatchSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafregional-geomatchset.html)
- [`AWS::WAFRegional::IPSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafregional-ipset.html)
- [`AWS::WAFRegional::RateBasedRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafregional-ratebasedrule.html)
- [`AWS::WAFRegional::RegexPatternSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafregional-regexpatternset.html)
- [`AWS::WAFRegional::Rule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafregional-rule.html)
- [`AWS::WAFRegional::SizeConstraintSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafregional-sizeconstraintset.html)
- [`AWS::WAFRegional::SqlInjectionMatchSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafregional-sqlinjectionmatchset.html)
- [`AWS::WAFRegional::WebACL`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafregional-webacl.html)
- [`AWS::WAFRegional::WebACLAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafregional-webaclassociation.html)
- [`AWS::WAFRegional::XssMatchSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafregional-xssmatchset.html)

</details>

<details>
<summary><strong>AWS::WAFv2</strong> - 6 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WAFv2.html">halaman resmi service</a></summary>

- [`AWS::WAFv2::IPSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafv2-ipset.html)
- [`AWS::WAFv2::LoggingConfiguration`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafv2-loggingconfiguration.html)
- [`AWS::WAFv2::RegexPatternSet`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafv2-regexpatternset.html)
- [`AWS::WAFv2::RuleGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafv2-rulegroup.html)
- [`AWS::WAFv2::WebACL`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafv2-webacl.html)
- [`AWS::WAFv2::WebACLAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wafv2-webaclassociation.html)

</details>

<details>
<summary><strong>AWS::WellArchitected</strong> - 9 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WellArchitected.html">halaman resmi service</a></summary>

- [`AWS::WellArchitected::AgentContext`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wellarchitected-agentcontext.html)
- [`AWS::WellArchitected::AgentGoal`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wellarchitected-agentgoal.html)
- [`AWS::WellArchitected::AgentOrganizationalProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wellarchitected-agentorganizationalprofile.html)
- [`AWS::WellArchitected::AgentProfile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wellarchitected-agentprofile.html)
- [`AWS::WellArchitected::AgentProfilePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wellarchitected-agentprofilepolicy.html)
- [`AWS::WellArchitected::Lens`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wellarchitected-lens.html)
- [`AWS::WellArchitected::Profile`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wellarchitected-profile.html)
- [`AWS::WellArchitected::ReviewTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wellarchitected-reviewtemplate.html)
- [`AWS::WellArchitected::Workload`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wellarchitected-workload.html)

</details>

<details>
<summary><strong>AWS::Wickr</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Wickr.html">halaman resmi service</a></summary>

- [`AWS::Wickr::Network`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wickr-network.html)

</details>

<details>
<summary><strong>AWS::Wisdom</strong> - 14 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_Wisdom.html">halaman resmi service</a></summary>

- [`AWS::Wisdom::AIAgent`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-aiagent.html)
- [`AWS::Wisdom::AIAgentVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-aiagentversion.html)
- [`AWS::Wisdom::AIGuardrail`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-aiguardrail.html)
- [`AWS::Wisdom::AIGuardrailVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-aiguardrailversion.html)
- [`AWS::Wisdom::AIPrompt`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-aiprompt.html)
- [`AWS::Wisdom::AIPromptVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-aipromptversion.html)
- [`AWS::Wisdom::Assistant`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-assistant.html)
- [`AWS::Wisdom::AssistantAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-assistantassociation.html)
- [`AWS::Wisdom::Content`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-content.html)
- [`AWS::Wisdom::ContentAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-contentassociation.html)
- [`AWS::Wisdom::KnowledgeBase`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-knowledgebase.html)
- [`AWS::Wisdom::MessageTemplate`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-messagetemplate.html)
- [`AWS::Wisdom::MessageTemplateVersion`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-messagetemplateversion.html)
- [`AWS::Wisdom::QuickResponse`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-wisdom-quickresponse.html)

</details>

<details>
<summary><strong>AWS::WorkSpaces</strong> - 5 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WorkSpaces.html">halaman resmi service</a></summary>

- [`AWS::WorkSpaces::ConnectionAlias`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspaces-connectionalias.html)
- [`AWS::WorkSpaces::Directory`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspaces-directory.html)
- [`AWS::WorkSpaces::Workspace`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspaces-workspace.html)
- [`AWS::WorkSpaces::WorkspaceIpGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspaces-workspaceipgroup.html)
- [`AWS::WorkSpaces::WorkspacesPool`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspaces-workspacespool.html)

</details>

<details>
<summary><strong>AWS::WorkspacesInstances</strong> - 3 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WorkspacesInstances.html">halaman resmi service</a></summary>

- [`AWS::WorkspacesInstances::Volume`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesinstances-volume.html)
- [`AWS::WorkspacesInstances::VolumeAssociation`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesinstances-volumeassociation.html)
- [`AWS::WorkspacesInstances::WorkspaceInstance`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesinstances-workspaceinstance.html)

</details>

<details>
<summary><strong>AWS::WorkSpacesThinClient</strong> - 1 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WorkSpacesThinClient.html">halaman resmi service</a></summary>

- [`AWS::WorkSpacesThinClient::Environment`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesthinclient-environment.html)

</details>

<details>
<summary><strong>AWS::WorkSpacesWeb</strong> - 10 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_WorkSpacesWeb.html">halaman resmi service</a></summary>

- [`AWS::WorkSpacesWeb::BrowserSettings`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesweb-browsersettings.html)
- [`AWS::WorkSpacesWeb::DataProtectionSettings`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesweb-dataprotectionsettings.html)
- [`AWS::WorkSpacesWeb::IdentityProvider`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesweb-identityprovider.html)
- [`AWS::WorkSpacesWeb::IpAccessSettings`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesweb-ipaccesssettings.html)
- [`AWS::WorkSpacesWeb::NetworkSettings`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesweb-networksettings.html)
- [`AWS::WorkSpacesWeb::Portal`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesweb-portal.html)
- [`AWS::WorkSpacesWeb::SessionLogger`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesweb-sessionlogger.html)
- [`AWS::WorkSpacesWeb::TrustStore`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesweb-truststore.html)
- [`AWS::WorkSpacesWeb::UserAccessLoggingSettings`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesweb-useraccessloggingsettings.html)
- [`AWS::WorkSpacesWeb::UserSettings`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-workspacesweb-usersettings.html)

</details>

<details>
<summary><strong>AWS::XRay</strong> - 4 resource type - <a href="https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_XRay.html">halaman resmi service</a></summary>

- [`AWS::XRay::Group`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-xray-group.html)
- [`AWS::XRay::ResourcePolicy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-xray-resourcepolicy.html)
- [`AWS::XRay::SamplingRule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-xray-samplingrule.html)
- [`AWS::XRay::TransactionSearchConfig`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-xray-transactionsearchconfig.html)

</details>

