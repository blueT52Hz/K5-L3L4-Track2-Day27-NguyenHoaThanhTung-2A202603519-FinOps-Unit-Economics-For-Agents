# Bài làm Ngày 27 · FinOps

Họ tên: Nguyễn Hoa Thanh Tùng
Mã sinh viên: 2A202603519

> Trả lời ngắn gọn, dẫn số liệu bạn chạy được. Câu hỏi đầy đủ nằm trong README của từng bài.

## Bài 1 · Unit economics

1. Haiku rẻ hơn Sonnet 20 lần mỗi lượt gọi (0,0005 USD so với 0,0100 USD). Tuy nhiên, chi phí mỗi ticket mà agent giải quyết được của Haiku cao gấp 3,93 lần (0,6486 USD so với 0,1652 USD). Với 100 ticket, Haiku chuyển 30 ticket cho nhân viên, tốn 45 USD, chiếm 99,12% tổng chi phí 45,40 USD.
2. Gọi x là chi phí nhân viên xử lý một ticket (USD). Với 100 ticket, chi phí model và công cụ của A là 100 × (3 × 0,01 + 0,002) = 3,20 USD. Của B là 100 × (4 × 0,0005 + 0,002) = 0,40 USD. Hai cấu hình hòa vốn khi (3,20 + 8x) / 92 = (0,40 + 30x) / 70, suy ra x ≈ 0,0851 USD mỗi lần chuyển cho nhân viên.
3. Đếm request có thể coi một lần thử lại là thêm một yêu cầu đã phục vụ dù ticket vẫn chưa được giải quyết. Giá mỗi token cũng bỏ qua chi phí công cụ và nhân viên. Trong thí nghiệm này, Haiku gọi 400 lần và giải quyết 70 ticket, còn Sonnet gọi 300 lần và giải quyết 92 ticket. Chia tổng chi phí cho số ticket agent giải quyết được giúp phản ánh cả chi phí của các lần thất bại.

## Bài 2 · Visibility & attribution

1. Trong dữ liệu prod đã phân bổ, acme đứng đầu với 0,1320 USD (40,8%), tiếp theo là lawfirm với 0,1160 USD (35,8%). Khoản chưa xác định tenant là 0,0270 USD (8,3%), lớn hơn chênh lệch 0,0160 USD. Nếu toàn bộ khoản đó thuộc lawfirm thì lawfirm sẽ đứng đầu với 0,1430 USD. Vì vậy cần đối soát trước khi kết luận.
2. Trước khi gọi model, gateway lấy user_id từ phiên đăng nhập hoặc tài khoản dịch vụ đã xác thực, feature từ cấu hình endpoint và model từ quyết định định tuyến. Chỉ từ chối khi vẫn thiếu trường bắt buộc sau bước bổ sung. Trong mẫu, req-007 thiếu user_id và req-008 thiếu feature, chiếm tổng cộng 5,8% chi phí prod. Tenant cần được kiểm tra riêng vì không thuộc ba trường bắt buộc.
3. Mình chọn showback để các tenant đối soát báo cáo trước khi thu phí, vì vẫn còn 8,3% chi phí chưa xác định được tenant. Rủi ro là các nhóm ít có động lực giảm chi phí khi chưa phải trả tiền trực tiếp. Có thể đặt ngân sách và gửi cảnh báo khi từng nhóm vượt ngưỡng.

## Bài 3 · Routing & cascade theo Pareto

![Đường Pareto của 11 ngưỡng Haiku → Sonnet. Ngưỡng 0,6 đạt 90,5% với chi phí thấp nhất trong nhóm đạt yêu cầu.](pareto.svg)

Mình vẽ biểu đồ từ [dữ liệu quét ngưỡng](pareto.csv). Bốn ngưỡng từ 0,0 đến 0,3 trùng nhau vì không có ticket nào chuyển lên Sonnet.

1. Với yêu cầu giải quyết ít nhất 90% ticket và chưa tính phí nhân viên, mình chọn ngưỡng 0,6. Trong 1.000 ticket giả lập, Haiku chuyển 174 ticket lên Sonnet và cả hệ thống giải quyết đúng 905 ticket (90,5%). Chi phí mỗi ticket giải quyết được giảm từ 0,008186 USD khi gọi thẳng Sonnet xuống 0,001994 USD, tiết kiệm 75,64%. Đổi lại, tỷ lệ giải quyết giảm 7,8 điểm phần trăm.
2. Khi nhân viên xử lý mỗi ticket còn lại với giá 1,50 USD, ngưỡng tốt nhất trong 11 ngưỡng đã thử tăng lên 1,0. Số ticket cần nhân viên giảm từ 95 xuống 17 so với ngưỡng 0,6, tiết kiệm 117 USD tiền nhân công. Tuy vậy, mình sẽ gọi thẳng Sonnet trong kịch bản này vì chi phí mỗi ticket giải quyết được là 0,03413 USD, thấp hơn mức 0,03454 USD của cascade tốt nhất.
3. Khi chưa tính phí nhân viên, chỉ ngưỡng 1,0 đắt hơn gọi thẳng Sonnet. Mọi ticket đều gọi cả Haiku và Sonnet, nên chi phí tăng 5% dù tỷ lệ giải quyết vẫn là 98,3%. Khi tính phí nhân viên 1,50 USD, cả 11 ngưỡng đều đắt hơn gọi thẳng Sonnet trên tập này.
4. Trước khi triển khai, mình sẽ kiểm tra trên tập ticket thực tế có nhãn, tách riêng khỏi tập chọn ngưỡng. Mình sẽ so sánh độ tin cậy của Haiku với tỷ lệ trả lời đúng theo từng nhóm ticket, đo phí nhân viên thực tế và độ trễ p95 khi gọi hai model liên tiếp. Vì ngưỡng 0,6 chỉ vượt yêu cầu 0,5 điểm phần trăm, mình sẽ chạy thử trên một phần nhỏ lưu lượng và theo dõi tỷ lệ giải quyết trước khi mở rộng.

## Bài 4 · Prompt caching

1. Với Sonnet, tỷ lệ cache hit hòa vốn là 20,8% cho TTL 5 phút và 51,3% cho TTL 1 giờ. Mình sẽ chọn TTL 1 giờ nếu nhiều request dùng lại cùng prefix sau hơn 5 phút và khoản tiết kiệm đủ bù phí ghi cao hơn. Ví dụ, nếu TTL 5 phút đạt 80% hit thì TTL 1 giờ phải đạt trên 87,7% để rẻ hơn, vì hệ số chi phí prefix phải thỏa mãn 2 − 1,95h < 0,29.
2. Khi đặt system, policy và tools trước mã đơn, cả 10 request dùng chung 8.000 token đầu nên mình ghi nhận 9 hit và 1 miss. Đặt mã đơn lên đầu khiến mỗi mã mới tạo một khóa cache khác. Chỉ A1 và B2 lặp lại nên có 2 hit và 8 miss. Mỗi lần miss vẫn phải ghi prefix với giá gấp 1,25 lần giá input thường ở TTL 5 phút. Nếu mọi mã đơn đều khác nhau, tỷ lệ hit sẽ là 0%.
3. Với 80% hit và TTL 5 phút, 500 token đầu ra tốn 0,005 USD, chiếm 49,8% tổng chi phí 0,01004 USD mỗi request. Ở mức 100.000 request/ngày trong 30 ngày, chi phí giảm từ 64.200 xuống 30.120 USD. Tiếp theo, mình sẽ thử rút gọn câu trả lời, loại bỏ nội dung lặp và kiểm tra lại tỷ lệ giải quyết đúng trước khi áp dụng.
4. Mình chạy [thí nghiệm trên llama.cpp](ex04_prompt_caching/benchmark_llama.py) bản 12977 với Qwen3-0.6B-Q4_K_M trên CPU, 4 luồng, 1 slot, cửa sổ ngữ cảnh 4.096 token và `--cache-ram 0`. Mỗi cách sắp xếp dùng cùng chuỗi 10 yêu cầu trong 4 lượt, đảo thứ tự thử giữa các lượt. Mình lặp phần chính sách 32 lần để tạo prefix dài và loại yêu cầu làm nóng khỏi thống kê.

   Mình quy ước một lượt hit khi ít nhất 50% token đầu vào được dùng lại, để vài token chung ở đầu câu không bị tính là hit. Mình lấy số token dùng lại từ `timings.cache_n` và số token xử lý mới từ `timings.prompt_n` theo [tài liệu llama-server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md). Mình đo TTFT từ lúc gửi yêu cầu đến khi nhận phần nội dung đầu tiên và so sánh trung vị của 40 yêu cầu mỗi cách.

   Kết quả từ [80 yêu cầu đo trên máy](llama_cache.csv)

   | Cách sắp xếp | Cache hit | Tỷ lệ token dùng lại | TTFT trung vị |
   |---|---:|---:|---:|
   | Phần ổn định trước | 36/40 (90%) | 87,4% | 130,48 ms |
   | Mã đơn trước | 0/40 (0%) | 1,1% | 1.965,23 ms |

   Mình đo được TTFT trung vị giảm 93,4% khi đặt phần ổn định trước. Sau yêu cầu đầu mỗi lượt, cách này dùng lại 308/317 token, còn cách đặt mã đơn trước chỉ dùng lại 4/317 token. Trong mô phỏng ở câu 2, A1 và B2 lặp lại nên có 2 hit vì mọi khóa đều được lưu. Khi chạy một slot và tắt bộ lưu nhiều phiên, hai mã này không xuất hiện liên tiếp nên không tạo hit. Thời gian đo phụ thuộc vào máy và độ dài prompt thực tế.

## Bài 5 · Semantic-cache trap

1. Ở ngưỡng 0,85, mình ghi nhận 8 lượt dùng cache trên 16 cặp câu hỏi. Trong đó 7 lượt sai, nên tỷ lệ sai là 7/8 = 87,5%. Ví dụ, hai câu hỏi về đơn #48213 và #48291 có độ tương đồng 0,892. Dùng lại câu trả lời có thể khiến khách nhận nhầm trạng thái giao hàng hoặc thấy thông tin đơn của người khác. Sau khi kiểm tra mã định danh, mình giữ được 1 lượt đúng và chặn cả 7 lượt sai.
2. Tăng ngưỡng lên 0,95 khiến cả 16 cặp đều trượt cache, kể cả cặp hỏi về giao hàng chủ nhật có cùng đáp án (0,924). Tỷ lệ sai hiển thị 0% vì không có lượt dùng cache nào. Khi đó cache cũng không tiết kiệm được lần gọi model nào.
3. Bộ lọc chỉ so sánh các từ chứa chữ số. Hai câu “Đơn #77 đã giao” và “Đơn #77 chưa giao” có cùng mã nhưng trái nghĩa. Bộ lọc cũng bỏ qua khác biệt giữa “thứ hai” và “thứ ba” khi ngày được viết bằng chữ.
4. Mình dùng [mã thực nghiệm](ex05_semantic_cache_trap/benchmark_embeddings.py) để so sánh trigram với vector lấy từ Qwen3-0.6B-Q4_K_M trên llama.cpp. Mình lấy trung bình vector của các token trong câu (mean pooling). Đây là mô hình sinh văn bản, nên kết quả chỉ phản ánh cách trích vector này. Mình chưa đo được Gemini vì môi trường thiếu API key và không kết nối được tới Google.

   Trên [16 cặp câu hỏi](embedding_local.csv), điểm cosine trung bình của 8 cặp cùng đáp án tăng từ 0,7468 lên 0,9549. Tuy nhiên, điểm của 8 cặp gần giống nhưng khác đáp án cũng tăng từ 0,8981 lên 0,9996.

   | Phương pháp ở ngưỡng 0,85 | Hit đúng | Hit sai | Tỷ lệ sai trong các hit |
   |---|---:|---:|---:|
   | Trigram | 1 | 7 | 87,5% |
   | Trigram có kiểm tra mã | 1 | 0 | 0% |
   | Qwen3 | 8 | 8 | 50% |
   | Qwen3 có kiểm tra mã | 8 | 0 | 0% |

   Với Qwen3, tỷ lệ sai trong các hit giảm vì có thêm 7 hit đúng, nhưng số hit sai tăng từ 7 lên 8. Ngay cả khi tăng ngưỡng lên 0,95, mình vẫn gặp đủ 8 hit sai và mất 3 hit đúng. Trên tập mẫu này, mình chọn ngưỡng 0,85 kèm kiểm tra mã để giữ cả 8 hit đúng và chặn 8 hit sai. Mình cần kiểm tra thêm các cặp mới trước khi áp dụng rộng hơn.

## Bài 6 · Log sampling

1. Trên 5.000 trace, mình giữ 8.538 trong 50.000 log, giảm 5,86 lần (82,92%) và giữ đủ 98/98 log ERROR. Riêng 567 trace có ERROR, WARN, thời gian xử lý trên 10 giây hoặc chi phí trên 1 USD đã chiếm 5.670 log. Vì phải giữ toàn bộ nhóm này, ngay cả khi bỏ hết log thông thường thì mức giảm cũng chỉ đạt 8,82 lần. Với 1 triệu log/ngày và 4 KB/log, chi phí ước tính giảm từ 2,10 xuống 0,36 USD/ngày.
2. Mình dùng chung bucket(trace_id) để các log cùng mức trong một trace được chọn nhất quán. Với trace bình thường, bucket dưới 1% giữ cả INFO và DEBUG, từ 1% đến dưới 10% chỉ giữ INFO. Nếu chọn ngẫu nhiên từng log, mình có thể thấy kết quả gọi công cụ nhưng thiếu bước dẫn đến lời gọi đó.
3. Head sampling quyết định ngay khi request bắt đầu, lúc chưa biết tổng thời gian và chi phí. Một request ban đầu bình thường có thể phải thử lại nhiều lần rồi vượt 10 giây hoặc 1 USD. Tail sampling cho phép mình đợi trace kết thúc để giữ trọn các bước gây chậm hoặc phát sinh chi phí.
4. Khi cần điều tra, mình sẽ tạm tăng tỷ lệ lấy mẫu DEBUG cho nhóm request bình thường của tính năng đang gặp vấn đề. Mình sẽ đặt giới hạn số log mỗi giờ, giảm mẫu ở các nhóm bình thường khác để bù và tự động khôi phục tỷ lệ cũ khi hết thời gian điều tra. Các trace bắt buộc vẫn được giữ đầy đủ.

## Bài 7 · Cut-validation gate

1. Phương án chỉ dùng Haiku rẻ nhất với 0,00049 USD mỗi ticket giải quyết được, giảm khoảng 94% so với Sonnet. Tuy nhiên, điểm đánh giá chỉ đạt 81,8%, dưới ngưỡng 90% và giảm 10,2 điểm phần trăm so với mức gốc 92%, vượt giới hạn 2 điểm phần trăm. Mình chọn cascade Haiku → Sonnet ở ngưỡng 0,6 vì đây là phương án duy nhất vượt qua cả 5 kiểm tra, tiết kiệm khoảng 76%.
2. Khi tắt hết máy chủ ban đêm, điểm đánh giá vẫn là 92% nhưng độ trễ p95 lên tới 9.400 ms và thời gian đến token đầu tiên (TTFT) p95 là 8.900 ms, vượt giới hạn tương ứng 4.000 ms và 800 ms. Mình sẽ khởi động máy trước giờ cao điểm và chuyển các yêu cầu hiếm gặp ban đêm sang API Sonnet trong lúc máy chưa sẵn sàng. Sau đó mình sẽ đo lại cả hai chỉ số và tính cả phí API để kiểm tra khoản tiết kiệm thực tế.
3. Đặt mã đơn lên đầu làm giảm khả năng dùng lại prefix. Chi phí mỗi ticket giải quyết được tăng từ 0,00819 lên 0,00910 USD, tức khoảng 11%. Mình sẽ chặn thay đổi này vì mục tiêu là giảm chi phí. Nếu chi phí bằng mức gốc thì cũng chưa có khoản tiết kiệm nào.
4. Mình sẽ chạy gate trong CI khi có thay đổi cấu hình router và trước khi triển khai. Mã thoát 1 sẽ chặn triển khai, đồng thời lưu kết quả để nhóm xem lý do. Mình đề xuất chỉ cho phép ngoại lệ khi người phụ trách dịch vụ và trưởng nhóm kỹ thuật cùng phê duyệt, ghi rõ lý do, thời hạn và phương án khôi phục cấu hình cũ.
