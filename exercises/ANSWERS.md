# Bài làm Ngày 27 · FinOps

Họ tên:
Mã sinh viên:

> Trả lời ngắn gọn, dẫn số liệu bạn chạy được. Câu hỏi đầy đủ nằm trong README của từng bài.

## Bài 1 · Unit economics

1. Haiku rẻ hơn Sonnet 20 lần mỗi lượt gọi (0,0005 USD so với 0,0100 USD). Tuy nhiên, chi phí mỗi ticket mà agent giải quyết được của Haiku cao gấp 3,93 lần (0,6486 USD so với 0,1652 USD). Với 100 ticket, Haiku chuyển 30 ticket cho nhân viên, tốn 45 USD, chiếm 99,12% tổng chi phí 45,40 USD.
2. Gọi x là chi phí nhân viên xử lý một ticket (USD). Với 100 ticket, chi phí model và công cụ của A là 100 × (3 × 0,01 + 0,002) = 3,20 USD. Của B là 100 × (4 × 0,0005 + 0,002) = 0,40 USD. Hai cấu hình hòa vốn khi (3,20 + 8x) / 92 = (0,40 + 30x) / 70, suy ra x ≈ 0,0851 USD mỗi lần chuyển cho nhân viên.
3. Đếm request có thể coi một lần thử lại là thêm một yêu cầu đã phục vụ dù ticket vẫn chưa được giải quyết. Giá mỗi token cũng bỏ qua chi phí công cụ và nhân viên. Trong thí nghiệm này, Haiku gọi 400 lần và giải quyết 70 ticket, còn Sonnet gọi 300 lần và giải quyết 92 ticket. Chia tổng chi phí cho số ticket agent giải quyết được giúp phản ánh cả chi phí của các lần thất bại.

## Bài 2 · Visibility & attribution

1. 
2. 
3. 

## Bài 3 · Routing & cascade theo Pareto

1. 
2. 
3. 
4. 

## Bài 4 · Prompt caching

1. 
2. 
3. 
4. (tuỳ chọn)

## Bài 5 · Semantic-cache trap

1. 
2. 
3. 
4. (tuỳ chọn)

## Bài 6 · Log sampling

1. 
2. 
3. 
4. 

## Bài 7 · Cut-validation gate

1. 
2. 
3. 
4. 
