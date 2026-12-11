# Bảng chuyển đổi xã, phường cũ → mới (sắp xếp đơn vị hành chính 1/7/2025)

Từ ngày 1/7/2025, Việt Nam giảm từ 63 xuống 34 tỉnh, bỏ cấp huyện, và sắp xếp
10.035 xã, phường, thị trấn thành 3.321 xã, phường, đặc khu. Bảng này cho biết
mỗi xã cũ (xã – huyện – tỉnh) nay thuộc xã mới nào (xã – tỉnh), ở dạng CSV và JSON.

Bảng có thêm các tên xã đã bị sáp nhập **trước** 1/7/2025, trong đợt sắp xếp
2023–2025. Ví dụ Phường 9, Quận 8 (TP.HCM) đã nhập vào phường Hưng Phú từ 1/1/2025,
rồi phường Hưng Phú nhập vào phường Chánh Hưng từ 1/7/2025; địa chỉ cũ ghi
"Phường 9, Quận 8" vẫn tra được ra phường Chánh Hưng.

Đây không phải nguồn chính thức. Khi cần dùng cho việc có giá trị pháp lý, hãy
đối chiếu văn bản nghị quyết (có bản sao trong [`refs/`](refs/)).

## Tệp dữ liệu

| Tệp | Nội dung |
|---|---|
| [`data/ward_mapping_2025.csv`](data/ward_mapping_2025.csv) | Bảng chính, 16 cột: tên, loại và mã GSO của xã, huyện, tỉnh cũ và xã, tỉnh mới. UTF-8 có BOM (mở thẳng bằng Excel không lỗi font). |
| [`data/ward_mapping_2025.json`](data/ward_mapping_2025.json) | Cùng nội dung, dạng mảng JSON, mỗi bản ghi một dòng. Mã là chuỗi, ô trống là `null`, `is_pre_2025` là `true`/`false`. |
| [`data/ward_mapping_2025_compat.csv`](data/ward_mapping_2025_compat.csv) | Dạng 13 cột, chỉ có tên, không có mã: mọi giá trị trong ngoặc kép, ô trống là NULL, có cột `new_district_*` (luôn trống) và `ingestion_timestamp`. Giữ để tương thích với các bảng đang dùng định dạng này. |
| [`data/ward_mapping_2025_review.txt`](data/ward_mapping_2025_review.txt) | Mọi quyết định mà bản dựng phải suy luận (tên viết khác, tên trùng, chỗ khác với bộ chuyển đổi có sẵn…), từng trường hợp một, để kiểm tra lại. |

Số liệu:

- 11.838 dòng. Đủ 10.035 xã cũ của 63 tỉnh và 5 huyện đảo không có xã (Bạch Long Vĩ, Cồn Cỏ, Hoàng Sa, Lý Sơn, Côn Đảo); đủ 3.321 xã mới của 34 tỉnh.
- 442 xã cũ bị chia cho từ 2 xã mới trở lên.
- 1.179 tên xã cũ hơn (giai đoạn 2023–2025), thành 1.267 dòng có `is_pre_2025 = true`.

## Các cột

| Cột | Ý nghĩa |
|---|---|
| `old_ward_code` | Mã xã cũ của GSO, 5 chữ số. Trống ở 5 huyện đảo không có xã. |
| `old_ward_name` | Tên xã cũ, không kèm loại: `Trúc Bạch`, `9` (Phường 9). |
| `old_ward_type` | `Phường`, `Xã`, `Thị trấn`. |
| `old_district_code` | Mã huyện cũ, 3 chữ số. |
| `old_district_name` | Tên huyện cũ, không kèm loại: `Ba Đình`, `8` (Quận 8). |
| `old_district_type` | `Quận`, `Huyện`, `Thị xã`, `Thành phố`. |
| `old_province_code` | Mã tỉnh cũ, 2 chữ số. |
| `old_province_name` | Tên tỉnh cũ, không kèm loại: `Hà Nội`, `Thái Bình`. |
| `old_province_type` | `Tỉnh`, `Thành phố`. |
| `new_ward_code` | Mã xã mới, 5 chữ số. |
| `new_ward_name` | Tên xã mới, không kèm loại. |
| `new_ward_type` | `Phường`, `Xã`, `Đặc khu`. |
| `new_province_code` | Mã tỉnh mới, 2 chữ số. |
| `new_province_name` | Tên tỉnh mới, không kèm loại. |
| `new_province_type` | `Tỉnh`, `Thành phố`. |
| `is_pre_2025` | `false`: xã có trong danh mục GSO ngày 18/7/2025 (danh mục ngay trước khi sắp xếp). `true`: xã đã bị sáp nhập trong giai đoạn 2023–2025; huyện, tỉnh và mã là của thời điểm đó. |

Mã giữ số 0 ở đầu (`00004`, `001`, `01`). Khi đọc bằng pandas hay Excel, đọc mọi cột là chuỗi.

## Cách dùng

Một xã cũ bị chia cho nhiều xã mới thì có **nhiều dòng**, mỗi xã mới một dòng.
Nối thẳng vào dữ liệu địa chỉ sẽ nhân bản các địa chỉ thuộc những xã đó; muốn chọn
đúng một xã mới thì cần thêm tên đường hoặc tọa độ.

```python
import pandas as pd

m = pd.read_csv("data/ward_mapping_2025.csv", dtype=str, keep_default_na=False)

# Xã cũ bị chia: cần thêm thông tin để chọn xã mới
split = m.groupby(["old_province_name", "old_district_name", "old_ward_name"]).filter(lambda g: len(g) > 1)

# Nối theo tên (tên không kèm loại; loại để phân biệt "Quận 8" với "Huyện 8" nếu có)
addresses = pd.read_csv("dia_chi.csv", dtype=str, keep_default_na=False)  # dữ liệu của bạn, cùng tên cột
keys = ["old_province_name", "old_district_type", "old_district_name", "old_ward_type", "old_ward_name"]
result = addresses.merge(m[keys + ["new_ward_type", "new_ward_name", "new_province_name"]], on=keys, how="left")
```

Tên giữ nguyên cách viết của danh mục GSO (có chỗ viết "Hoà", có chỗ "Hòa"). Nên chuẩn
hóa Unicode (NFC) và cách đặt dấu trước khi nối theo tên, hoặc nối theo mã nếu dữ liệu
của bạn có mã GSO.

## Cách làm

1. **Phần chính** (xã trong danh mục 18/7/2025). Mỗi xã mới có một đoạn "hình thành
   trên cơ sở…" lấy từ nghị quyết (bản trên sapnhap.bando.com.vn). Đoạn này được
   tách ra từng xã cũ rồi đối chiếu với danh mục GSO. Khi một tên trùng với nhiều xã
   cũ, bản dựng chọn theo thứ tự: huyện mà văn bản nêu; huyện của các xã cũ khác cùng
   nhập vào xã mới đó; khoảng cách. Các xã cũ mà văn bản không nêu tên dùng bộ chuyển
   đổi của vietnamadminunits.
2. **Tên cũ hơn** (`is_pre_2025`). Từ 7 bản danh mục GSO (4/2023 đến 3/2025, qua dvhcvn),
   lấy mọi xã không còn trong danh mục 18/7/2025, rồi tìm xã đang thay thế nó: mã GSO
   vẫn còn; bảng tên xã đã sáp nhập của vietnamadminunits (giới hạn trong các huyện liên
   quan); xã cùng tên trong các huyện đó; và 5 trường hợp đối chiếu tay với văn bản
   nghị quyết (ghi trong `OVERRIDES` ở [`src/pre2025_names.py`](src/pre2025_names.py)).
   Từ đó đi tiếp theo phần chính để ra xã mới.

Mọi bước suy luận đều được ghi vào `ward_mapping_2025_review.txt`.

## Kiểm tra

- Mọi xã cũ và mọi xã mới đều có mặt, không có dòng trùng.
- Quận 8 (TP.HCM) khớp Nghị quyết 1685/NQ-UBTVQH15; 42 tên cũ ở TP.HCM khớp danh
  sách của Nghị quyết 1278/NQ-UBTVQH15.
- Các trường hợp trùng tên khó ở Tuyên Quang, Hải Phòng, Cần Thơ được đối chiếu với
  văn bản nghị quyết.
- 30 chỗ bảng này khác bộ chuyển đổi của vietnamadminunits: bảng này theo văn bản
  chính thức. Danh sách nằm trong tệp review.

## Giới hạn

- **Xã bị chia** chỉ cho biết các xã mới có thể nhận, không cho biết địa chỉ nào sang xã nào.
- **Tên cũ hơn** có thể sót một số trường hợp xã bị chia ngoài TP.HCM: bảng tên của
  vietnamadminunits thường chỉ ghi một phía. TP.HCM đã được đối chiếu đủ.
- **Chỉ có tên từ 4/2023.** Các xã sáp nhập trong đợt 2019–2021 không có.
- **Loại xã mới là loại hiện tại.** 22 xã ở Bắc Ninh và Đồng Nai đã lên phường sau
  1/7/2025; tệp review liệt kê các xã này.
- **Tên và loại xã cũ theo danh mục GSO**, trừ 3 lỗi loại đã sửa (Phường 5 và Phường 15
  của Phú Nhuận, thị trấn Ngọc Lặc bị ghi là "Xã").
- Một tên cũ (Trung Tự, Hà Nội) có hai nguồn chỉ về hai xã khác nhau; bảng giữ cả hai.

## Dựng lại

Python 3, chỉ dùng thư viện chuẩn. Dữ liệu đầu vào đã có sẵn trong [`sources/`](sources/)
(ghim theo commit), nên không cần mạng.

```sh
python3 src/build_ward_mapping_2025.py              # khoảng 1,5 phút, ghi vào data/
python3 src/build_ward_mapping_2025.py bang_cu.csv  # so sánh thêm với một bảng dạng compat
python3 tools/fetch_refs.py                         # tải các văn bản tham chiếu còn thiếu
```

`ingestion_timestamp` trong tệp compat là thời điểm dựng; đặt biến môi trường
`SOURCE_DATE_EPOCH` để cố định giá trị này.

## Nguồn và giấy phép

- Danh mục xã cũ (GSO, 18/7/2025), văn bản "trước sáp nhập" (sapnhap.bando.com.vn), bộ
  chuyển đổi và bảng tên đã sáp nhập: [vietnamadminunits](https://github.com/tranngocminhhieu/vietnamadminunits) (MIT).
- Danh mục xã và tỉnh mới: [vietnamese-provinces-database](https://github.com/thanglequoc/vietnamese-provinces-database) (MIT).
- Danh mục GSO theo thời gian, 2023–2025: [dvhcvn](https://github.com/daohoangson/dvhcvn) (GPL-3.0).
- Văn bản nghị quyết: báo Đại biểu Nhân dân (daibieunhandan.vn). Văn bản quy phạm pháp
  luật không thuộc đối tượng bảo hộ quyền tác giả (Luật Sở hữu trí tuệ, Điều 15). Xem
  [`refs/README.md`](refs/README.md).

Chi tiết từng tệp nguồn và commit: [`sources/README.md`](sources/README.md).

Vì một phần dữ liệu lấy từ dvhcvn (GPL-3.0), toàn bộ kho này, cả mã lẫn dữ liệu, phát hành
theo [GPL-3.0](LICENSE).
