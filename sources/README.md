# Dữ liệu đầu vào

Các tệp ở đây là bản sao, tải đúng theo commit đã ghim, để bản dựng chạy được mà
không cần mạng. Nếu xóa một tệp, `src/sources.py` sẽ tải lại tệp đó từ đường dẫn
gốc. Không sửa tay các tệp này.

| Tệp | Nguồn | Giấy phép | Dùng để |
|---|---|---|---|
| `danhmuchanhchinh.gso.gov.vn_ward_2025-07-18.csv` | [vietnamadminunits](https://github.com/tranngocminhhieu/vietnamadminunits) @ `7fac8c45`, `data/raw/` | MIT | Danh mục 10.035 xã cũ của Tổng cục Thống kê (GSO), bản 18/7/2025: tên, loại, mã của xã, huyện, tỉnh cũ |
| `sapnhap.bando.com.vn_ward_2025-07-17.csv` | vietnamadminunits @ `7fac8c45`, `data/raw/` | MIT | Văn bản "trước sáp nhập" của từng xã mới, lấy từ sapnhap.bando.com.vn (theo các nghị quyết 1654–1687/NQ-UBTVQH15) |
| `convert_legacy_2025_simple.csv` | vietnamadminunits @ `7fac8c45`, `data/interim/` | MIT | Bảng chuyển đổi của vietnamadminunits: dùng cho các xã cũ mà văn bản không nêu tên, và cho 5 huyện đảo không có xã |
| `legacy_63-province-10040-ward_with_location.csv` | vietnamadminunits @ `7fac8c45`, `data/processed/` | MIT | Tọa độ xã cũ, để phân xử các tên trùng nhau theo khoảng cách |
| `alias_ward.csv` | vietnamadminunits @ `7fac8c45`, `data/alias_keywords/legacy/` | MIT | Bảng tên các xã đã sáp nhập trước 7/2025, dùng cho các tên cũ hơn |
| `simplified_json_generated_data_vn_units.json` | [vietnamese-provinces-database](https://github.com/thanglequoc/vietnamese-provinces-database) @ `8b78ba51`, `json/` | MIT | Danh mục 3.321 xã mới và 34 tỉnh mới: tên, loại, mã |
| `dvhcvn_<ngày>_<commit>.json` (7 tệp) | [dvhcvn](https://github.com/daohoangson/dvhcvn), `data/dvhcvn.json` tại các commit ghi trong tên tệp | GPL-3.0 | Danh mục GSO tại 7 thời điểm từ 10/4/2023 đến 1/3/2025, để tìm các tên đã bị sáp nhập trước 7/2025 |

Commit đầy đủ:

- vietnamadminunits: `7fac8c45805aad9916b17237c54baf4502303b93`
- vietnamese-provinces-database: `8b78ba5118715e1fa81769286724db79346abf52`
- dvhcvn: xem `SNAPSHOTS` trong [`src/sources.py`](../src/sources.py)

Văn bản giấy phép của từng nguồn nằm trong [`LICENSES/`](LICENSES/).
