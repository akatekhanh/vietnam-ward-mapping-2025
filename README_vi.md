<p align="center">
  <img src="docs/assets/banner.svg" alt="Bảng chuyển đổi xã, phường 2025: 63 → 34 tỉnh, 3 → 2 cấp, 10.035 → 3.321 xã" width="100%" />
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/webuild-community/badge/master/svg/made.svg" alt="Made in Vietnam" />
  <a href="https://github.com/akatekhanh/vietnam-ward-mapping-2025/releases/latest"><img src="https://img.shields.io/github/v/release/akatekhanh/vietnam-ward-mapping-2025?label=dataset" alt="Bản phát hành mới nhất" /></a>
  <a href="https://github.com/akatekhanh/vietnam-ward-mapping-2025/actions/workflows/ci.yml"><img src="https://github.com/akatekhanh/vietnam-ward-mapping-2025/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://github.com/thanglequoc/vietnamese-provinces-database"><img src="https://img.shields.io/badge/new%20codes-vietnamese--provinces--database%20v5.2.0-2f6f9f" alt="Mã mới trùng với vietnamese-provinces-database v5.2.0" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/akatekhanh/vietnam-ward-mapping-2025" alt="Giấy phép" /></a>
</p>

<p align="center"><a href="README.md">English</a> · <b>Tiếng Việt</b></p>

# Bảng chuyển đổi xã, phường cũ → mới (sắp xếp đơn vị hành chính 1/7/2025)

Bảng này cho biết mỗi xã cũ nay thuộc xã mới nào. Có sẵn dạng CSV, JSON và script nhập
cho PostgreSQL, MySQL, SQL Server, Oracle, SQLite, MongoDB.

Nếu bảng này giúp bạn chuyển dữ liệu địa chỉ, hãy tặng repo một ⭐ để những nhóm khác gặp
cùng vấn đề tìm thấy nó dễ hơn.

## Tổng quan

Từ ngày 1/7/2025, Việt Nam giảm từ 63 xuống 34 tỉnh, bỏ cấp huyện, và sắp xếp 10.035 xã,
phường, thị trấn thành 3.321 xã, phường, đặc khu. Mọi địa chỉ lưu trước ngày đó (dữ liệu khách
hàng, địa chỉ giao hàng, hồ sơ nhân sự, eKYC…) vẫn ghi tỉnh → huyện → xã. Bảng này chuyển
từng địa chỉ đó sang tỉnh → xã mới.

| Địa chỉ cũ | Địa chỉ mới |
|---|---|
| Phường Lê Hồng Phong, Thành phố Thái Bình, Tỉnh Thái Bình | Phường Thái Bình, Tỉnh Hưng Yên |
| Huyện Côn Đảo, Tỉnh Bà Rịa - Vũng Tàu | Đặc khu Côn Đảo, Thành phố Hồ Chí Minh |
| Phường 9, Quận 8, Thành phố Hồ Chí Minh (đã nhập vào Hưng Phú từ 1/1/2025) | Phường Chánh Hưng, Thành phố Hồ Chí Minh |
| Phường Điện Biên, Quận Ba Đình, Hà Nội (bị chia) | Ba Đình, Hoàn Kiếm, Ô Chợ Dừa hoặc Văn Miếu - Quốc Tử Giám |

Bảng có gì:

- **Đủ.** Đủ 10.035 xã cũ của 63 tỉnh và 5 huyện đảo không có xã, chuyển sang đủ 3.321 xã mới
  của 34 tỉnh. Không thiếu, không có dòng trùng.
- **Cả tên cũ hơn.** 1.179 tên xã đã mất trong đợt sắp xếp 2023–2025 vẫn tra được, nên địa chỉ
  ghi trước năm 2025 vẫn chuyển được.
- **Xã bị chia ghi rõ.** 442 xã cũ bị chia cho nhiều xã mới có mỗi xã mới một dòng, không bao giờ
  âm thầm chọn sai.
- **Mã chính thức.** Mã GSO ở cả hai phía. Mã mới trùng với
  [vietnamese-provinces-database](https://github.com/thanglequoc/vietnamese-provinces-database) v5.2.0,
  nên nối thẳng được vào bảng `wards` và `provinces` của kho đó.
- **Truy được nguồn.** Mỗi dòng lấy từ văn bản nghị quyết của Ủy ban Thường vụ Quốc hội (có bản
  sao trong [`refs/`](refs/)). Mọi quyết định mà bản dựng phải suy luận đều được ghi vào
  [`docs/ward_mapping_2025_review.txt`](docs/ward_mapping_2025_review.txt).

Đây không phải nguồn chính thức. Khi cần dùng cho việc có giá trị pháp lý, hãy đối chiếu văn bản
nghị quyết.

## Tải về

| Định dạng | Tệp |
|---|---|
| CSV | [`csv/ward_mapping_2025.csv`](csv/ward_mapping_2025.csv) (UTF-8 có BOM, mở bằng Excel không lỗi font) |
| JSON | [`json/ward_mapping_2025.json`](json/ward_mapping_2025.json) (mảng đối tượng, mỗi bản ghi một dòng) |
| PostgreSQL | [`postgresql/`](postgresql/) |
| MySQL / MariaDB | [`mysql/`](mysql/) |
| SQL Server | [`sqlserver/`](sqlserver/) |
| Oracle | [`oracle/`](oracle/) |
| SQLite | [`sqlite/`](sqlite/) |
| MongoDB | [`mongodb/`](mongodb/) (nhập từ tệp JSON) |

Mỗi bản phát hành có thêm tệp zip cho từng định dạng ở
[trang Releases](https://github.com/akatekhanh/vietnam-ward-mapping-2025/releases/latest).
Bấm Watch → Releases để nhận thông báo khi có bản sửa.

Tệp [`csv/ward_mapping_2025_compat.csv`](csv/ward_mapping_2025_compat.csv) là dạng 13 cột, chỉ có
tên, không có mã: mọi giá trị trong ngoặc kép, ô trống là NULL, có cột `new_district_*` (luôn
trống) và `ingestion_timestamp`. Giữ để tương thích với các bảng đang dùng định dạng này.

## Cài đặt

Mỗi thư mục SQL có một script `CreateTables` và một script `ImportData`. Chạy theo đúng thứ tự đó.

```sh
# PostgreSQL
psql -U <user> -d <database> -v ON_ERROR_STOP=1 -f postgresql/postgresql_CreateTables_ward_mapping_2025.sql
psql -U <user> -d <database> -v ON_ERROR_STOP=1 -f postgresql/postgresql_ImportData_ward_mapping_2025.sql

# MySQL / MariaDB
mysql -u <user> -p --default-character-set=utf8mb4 <database> < mysql/mysql_CreateTables_ward_mapping_2025.sql
mysql -u <user> -p --default-character-set=utf8mb4 <database> < mysql/mysql_ImportData_ward_mapping_2025.sql

# SQLite
sqlite3 ward_mapping.db < sqlite/sqlite_CreateTables_ward_mapping_2025.sql
sqlite3 ward_mapping.db < sqlite/sqlite_ImportData_ward_mapping_2025.sql
```

SQL Server, Oracle và MongoDB cần thêm một hai tham số để giữ đúng tiếng Việt; xem README trong
[`sqlserver/`](sqlserver/), [`oracle/`](oracle/) và [`mongodb/`](mongodb/).

Python, không cần cơ sở dữ liệu:

```python
import pandas as pd

m = pd.read_csv("csv/ward_mapping_2025.csv", dtype=str, keep_default_na=False)
```

Đọc mọi cột là chuỗi: mã giữ số 0 ở đầu (`00004`, `001`, `01`).

## Cấu trúc bảng

### `ward_mapping_2025`

Mỗi cặp (xã cũ, xã mới) một dòng. Tệp CSV và JSON có cùng các cột, trừ `id`.

| Cột | Ý nghĩa |
|---|---|
| `id` | Số thứ tự dòng, từ 1. Có thể đổi giữa các bản phát hành; hãy nối theo mã. |
| `old_ward_code` | Mã xã cũ của GSO, 5 chữ số. Trống ở 5 huyện đảo không có xã. |
| `old_ward_name` | Tên xã cũ, không kèm loại: `Trúc Bạch`, `9` (Phường 9). |
| `old_ward_type` | `Phường`, `Xã`, `Thị trấn`. |
| `old_district_code` | Mã huyện cũ, 3 chữ số. |
| `old_district_name` | Tên huyện cũ, không kèm loại: `Ba Đình`, `8` (Quận 8). |
| `old_district_type` | `Quận`, `Huyện`, `Thị xã`, `Thành phố`. |
| `old_province_code` | Mã tỉnh cũ, 2 chữ số. |
| `old_province_name` | Tên tỉnh cũ, không kèm loại: `Hà Nội`, `Thái Bình`. |
| `old_province_type` | `Tỉnh`, `Thành phố`. |
| `new_ward_code` | Mã xã mới, 5 chữ số. Trùng với `wards.code` của vietnamese-provinces-database. |
| `new_ward_name` | Tên xã mới, không kèm loại. |
| `new_ward_type` | `Phường`, `Xã`, `Đặc khu`. |
| `new_province_code` | Mã tỉnh mới, 2 chữ số. Trùng với `provinces.code` của vietnamese-provinces-database. |
| `new_province_name` | Tên tỉnh mới, không kèm loại. |
| `new_province_type` | `Tỉnh`, `Thành phố`. |
| `is_pre_2025` | `false`: xã có trong danh mục GSO ngày 18/7/2025 (danh mục ngay trước khi sắp xếp). `true`: tên đã bị sáp nhập trong giai đoạn 4/2023–6/2025; huyện, tỉnh và mã là của thời điểm đó. |

Xem trước dữ liệu:

| old_ward_code | old_ward_name | old_district_name | old_province_name | new_ward_code | new_ward_name | new_province_name | is_pre_2025 |
|---|---|---|---|---|---|---|---|
| 00004 | Trúc Bạch | Ba Đình | Hà Nội | 00004 | Ba Đình | Hà Nội | false |
| 00010 | Nguyễn Trung Trực | Ba Đình | Hà Nội | 00004 | Ba Đình | Hà Nội | true |
| 27403 | Hưng Phú | 8 | Hồ Chí Minh | 27418 | Chánh Hưng | Hồ Chí Minh | false |
| 27403 | 9 | 8 | Hồ Chí Minh | 27418 | Chánh Hưng | Hồ Chí Minh | true |

Ba điều cần biết trước khi nối bảng:

1. **Xã cũ bị chia có nhiều dòng**, mỗi xã mới một dòng. Nối thẳng dữ liệu địa chỉ vào bảng này sẽ
   nhân bản các địa chỉ thuộc những xã đó. Muốn chọn đúng một xã mới thì cần thêm tên đường hoặc
   tọa độ.
2. **Xã đổi tên có mỗi tên một dòng**, cùng một mã (Văn Miếu, sau là Văn Miếu - Quốc Tử Giám, đều
   là `00181`). Khi nối theo mã, dùng `DISTINCT` trên mã mới.
3. **Tên giữ nguyên cách viết của danh mục GSO** (có chỗ viết "Hoà", có chỗ "Hòa"). Nên chuẩn hóa
   Unicode (NFC) và cách đặt dấu trước khi nối theo tên, hoặc nối theo mã nếu dữ liệu của bạn có mã.

### `ward_mapping_2025_metadata`

Một dòng duy nhất: `dataset_version` (ví dụ `v1.0.0`) và `released_at`, để biết cơ sở dữ liệu
đang chứa bản phát hành nào.

## Truy vấn mẫu

Xã mới của một mã xã cũ:

```sql
SELECT DISTINCT new_ward_code, new_ward_type, new_ward_name, new_province_name
FROM ward_mapping_2025
WHERE old_ward_code = '27403';
```

Cũng vậy, nhưng theo tên (Phường 9, Quận 8, Thành phố Hồ Chí Minh):

```sql
SELECT DISTINCT new_ward_type, new_ward_name, new_province_name
FROM ward_mapping_2025
WHERE old_province_name = 'Hồ Chí Minh'
  AND old_district_type = 'Quận' AND old_district_name = '8'
  AND old_ward_type = 'Phường' AND old_ward_name = '9';
```

Các xã cũ bị chia, và bị chia cho bao nhiêu xã mới:

```sql
SELECT old_ward_code, old_ward_name, old_district_name, old_province_name,
       COUNT(DISTINCT new_ward_code) AS new_wards
FROM ward_mapping_2025
WHERE is_pre_2025 = FALSE   -- dùng 0 trên SQL Server, Oracle và SQLite
GROUP BY old_ward_code, old_ward_name, old_district_name, old_province_name
HAVING COUNT(DISTINCT new_ward_code) > 1
ORDER BY new_wards DESC;
```

Những xã cũ hợp thành một xã mới:

```sql
SELECT old_ward_type, old_ward_name, old_district_type, old_district_name, is_pre_2025
FROM ward_mapping_2025
WHERE new_ward_code = '27418'
ORDER BY old_ward_code;
```

Cập nhật một bảng đang lưu mã xã cũ, để riêng các xã bị chia cho người kiểm tra (PostgreSQL):

```sql
WITH one_to_one AS (
  SELECT old_ward_code, MIN(new_ward_code) AS new_ward_code
  FROM ward_mapping_2025
  WHERE old_ward_code IS NOT NULL
  GROUP BY old_ward_code
  HAVING COUNT(DISTINCT new_ward_code) = 1
)
UPDATE customers AS c
SET ward_code = o.new_ward_code
FROM one_to_one AS o
WHERE c.ward_code = o.old_ward_code;
```

Khi có [vietnamese-provinces-database](https://github.com/thanglequoc/vietnamese-provinces-database)
trong cùng cơ sở dữ liệu, lấy thêm tên đầy đủ và mã bưu chính:

```sql
SELECT m.old_ward_name, m.old_district_name, w.full_name, w.postal_code, p.full_name AS province
FROM ward_mapping_2025 m
JOIN wards w ON w.code = m.new_ward_code
JOIN provinces p ON p.code = w.province_code
WHERE m.old_ward_code = '27403';
```

## Cách làm

1. **Phần chính** (xã trong danh mục 18/7/2025). Mỗi xã mới có một đoạn "hình thành trên cơ sở…"
   lấy từ nghị quyết (các nghị quyết 1654–1687/NQ-UBTVQH15, bản trên sapnhap.bando.com.vn). Đoạn
   này được tách ra từng xã cũ rồi đối chiếu với danh mục GSO. Khi một tên trùng với nhiều xã cũ,
   bản dựng chọn theo thứ tự: huyện mà văn bản nêu; huyện của các xã cũ khác cùng nhập vào xã mới
   đó; khoảng cách. Các xã cũ mà văn bản không nêu tên dùng bộ chuyển đổi của
   [vietnamadminunits](https://github.com/tranngocminhhieu/vietnamadminunits).
2. **Tên cũ hơn** (`is_pre_2025`). Từ 7 bản danh mục GSO (4/2023 đến 3/2025, qua
   [dvhcvn](https://github.com/daohoangson/dvhcvn)), lấy mọi xã không còn trong danh mục 18/7/2025,
   rồi tìm xã đang thay thế nó: mã GSO vẫn còn; bảng tên xã đã sáp nhập của vietnamadminunits (giới
   hạn trong các huyện liên quan); xã cùng tên trong các huyện đó; và 5 trường hợp đối chiếu tay với
   văn bản nghị quyết (ghi trong `OVERRIDES` ở [`src/pre2025_names.py`](src/pre2025_names.py)). Từ
   đó đi tiếp theo phần chính để ra xã mới.

Kiểm tra, chạy ở mỗi lần push bằng [CI](.github/workflows/ci.yml):

- Mọi xã cũ và mọi xã mới đều có mặt, không có dòng trùng; CSV, JSON và mọi script SQL có cùng
  các dòng. Script SQLite được nhập thật; script PostgreSQL và MySQL được nhập vào máy chủ thật.
- Quận 8 (TP.HCM) khớp Nghị quyết 1685/NQ-UBTVQH15; 42 tên cũ ở TP.HCM khớp danh sách của Nghị
  quyết 1278/NQ-UBTVQH15. Các trường hợp trùng tên khó ở Tuyên Quang, Hải Phòng, Cần Thơ được đối
  chiếu với văn bản nghị quyết.
- 30 chỗ bảng này khác bộ chuyển đổi của vietnamadminunits: bảng này theo văn bản chính thức.
  Danh sách nằm trong tệp review.

## Giới hạn

- **Xã bị chia** chỉ cho biết các xã mới có thể nhận, không cho biết địa chỉ nào sang xã nào.
- **Tên cũ hơn** có thể sót một số trường hợp xã bị chia ngoài TP.HCM: bảng tên của
  vietnamadminunits thường chỉ ghi một phía. TP.HCM đã được đối chiếu đủ.
- **Chỉ có tên từ 4/2023.** Các xã sáp nhập trong đợt 2019–2021 không có.
- **Loại xã mới là loại hiện tại.** 22 xã ở Bắc Ninh và Đồng Nai đã lên phường sau 1/7/2025; tệp
  review liệt kê các xã này.
- **Tên và loại xã cũ theo danh mục GSO**, trừ 3 lỗi loại đã sửa (Phường 5 và Phường 15 của Phú
  Nhuận, thị trấn Ngọc Lặc bị ghi là "Xã").
- Một tên cũ (Trung Tự, Hà Nội) có hai nguồn chỉ về hai xã khác nhau; bảng giữ cả hai.

## Dựng lại

Python 3, chỉ dùng thư viện chuẩn. Dữ liệu đầu vào đã có sẵn trong [`sources/`](sources/) (ghim
theo commit), nên không cần mạng.

```sh
python3 src/build_ward_mapping_2025.py              # khoảng 1,5 phút, ghi lại mọi định dạng
python3 src/build_ward_mapping_2025.py bang_cu.csv  # so sánh thêm với một bảng dạng compat
python3 -m unittest discover -s tests               # kiểm tra kết quả
python3 tools/fetch_refs.py                         # tải các văn bản tham chiếu còn thiếu
```

`ingestion_timestamp` trong tệp compat là thời điểm dựng; đặt biến môi trường `SOURCE_DATE_EPOCH`
để cố định giá trị này.

## Hỏi đáp

### Vì sao có 11.838 dòng mà không phải 10.035?

10.035 là số xã cũ. Xã bị chia có thêm mỗi xã mới một dòng, tên cũ hơn thêm 1.267 dòng, và 5 huyện
đảo mỗi huyện một dòng.

### Bảng này có thay thế vietnamese-provinces-database không?

Không, hai bảng dùng cùng nhau. Kho đó là danh mục các đơn vị mới, có tên tiếng Anh, mã bưu chính
và ranh giới. Kho này là cầu nối từ đơn vị cũ sang đơn vị mới. Tác giả kho đó đã cho biết không có
kế hoạch làm bộ chuyển đổi cũ → mới
([#112](https://github.com/thanglequoc/vietnamese-provinces-database/issues/112),
[#182](https://github.com/thanglequoc/vietnamese-provinces-database/issues/182)), nên kho này lấp
chỗ trống đó, dùng cùng bộ mã.

### Khác gì các bộ chuyển đổi khác?

Kho này dựa trên dữ liệu của vietnamadminunits và thêm ba điều: theo văn bản nghị quyết ở những chỗ
hai bên khác nhau (30 xã), có các tên đã sáp nhập trong 2023–2025, và có sẵn script nhập cho sáu hệ
cơ sở dữ liệu thay vì một thư viện cho một ngôn ngữ.

### Dùng trong sản phẩm thương mại được không?

Kho phát hành theo GPL-3.0 vì một phần dữ liệu lấy từ dvhcvn (GPL-3.0). Dùng bên trong hệ thống
của bạn thì không phải công bố gì. Nếu phân phối lại dữ liệu, dưới dạng tệp hay nằm trong phần mềm
bạn phát hành, thì phần đó theo GPL-3.0. Đây không phải tư vấn pháp lý.

### Tôi thấy một dòng sai

Hãy [mở issue](https://github.com/akatekhanh/vietnam-ward-mapping-2025/issues/new/choose) kèm xã cũ,
xã mới đúng theo bạn, và nghị quyết (số hiệu, điều khoản) làm căn cứ.

## Nguồn và giấy phép

- Danh mục xã cũ (GSO, 18/7/2025), văn bản "trước sáp nhập" (sapnhap.bando.com.vn), bộ chuyển đổi
  và bảng tên đã sáp nhập: [vietnamadminunits](https://github.com/tranngocminhhieu/vietnamadminunits) (MIT).
- Danh mục xã và tỉnh mới: [vietnamese-provinces-database](https://github.com/thanglequoc/vietnamese-provinces-database) (MIT).
- Danh mục GSO theo thời gian, 2023–2025: [dvhcvn](https://github.com/daohoangson/dvhcvn) (GPL-3.0).
- Văn bản nghị quyết: báo Đại biểu Nhân dân (daibieunhandan.vn). Văn bản quy phạm pháp luật không
  thuộc đối tượng bảo hộ quyền tác giả (Luật Sở hữu trí tuệ, Điều 15). Xem [`refs/README.md`](refs/README.md).

Chi tiết từng tệp nguồn và commit: [`sources/README.md`](sources/README.md). Vì một phần dữ liệu
lấy từ dvhcvn (GPL-3.0), toàn bộ kho này, cả mã lẫn dữ liệu, phát hành theo [GPL-3.0](LICENSE).

## Người đóng góp

<a href="https://github.com/akatekhanh/vietnam-ward-mapping-2025/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=akatekhanh/vietnam-ward-mapping-2025" alt="Người đóng góp" />
</a>

## Lịch sử sao

[![Star History Chart](https://api.star-history.com/svg?repos=akatekhanh/vietnam-ward-mapping-2025&type=Date)](https://www.star-history.com/#akatekhanh/vietnam-ward-mapping-2025&Date)
