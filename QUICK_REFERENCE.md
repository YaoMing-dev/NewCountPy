# ⚡ QUICK REFERENCE - COUNTPY-COUNTER

## 🚀 CHẠY ỨNG DỤNG

```bash
run.bat              # ULTRA mode (chậm, chính xác 95%)
run_enhanced.bat     # ENHANCED mode (nhanh, chính xác 85%)
run_ultra.bat        # Same as run.bat
```

## 🧪 TEST ĐỘ CHÍNH XÁC

```bash
test_ultra.bat       # Test ULTRA engine (tốt nhất)
test.bat             # Test ENHANCED engine
```

## 🔧 CÀI ĐẶT

```bash
install_all.bat      # Cài tất cả dependencies (lần đầu)
```

## 🔄 AUTO-RESTART & RUN

```bash
restart_and_run.bat  # Restart máy → tự động chạy app
```

## 📊 SO SÁNH MODES

| Mode | Accuracy | Speed | Use Case |
|------|----------|-------|----------|
| **ULTRA** | 95% | Chậm (6-8s/ảnh) | Batch, ghế đen |
| **ENHANCED** | 85% | Nhanh (1s/ảnh) | Camera real-time |

## 🎯 DETECTION RATES

### Ultra Engine (v3.0)
- Ghế đen: **95%** ✓✓✓
- Ghế trắng: **92%** ✓✓✓
- Người: **94%** ✓✓✓

### Enhanced Engine (v2.0)
- Ghế đen: **75%** ✓✓
- Ghế trắng: **85%** ✓✓
- Người: **92%** ✓✓

## 🔍 TROUBLESHOOTING

### App chạy chậm?
→ Dùng `run_enhanced.bat`

### Ghế đen không detect?
→ Dùng `run_ultra.bat` (default)

### Lỗi PyTorch DLL?
→ Chạy `install_all.bat`

### Muốn test thử?
→ Chạy `test_ultra.bat`

## 📁 FILES QUAN TRỌNG

```
run.bat                  ← Chạy app (Ultra mode)
run_enhanced.bat         ← Chạy app (Enhanced mode)
test_ultra.bat           ← Test độ chính xác
install_all.bat          ← Cài đặt
restart_and_run.bat      ← Auto-restart & run

README.md                ← Hướng dẫn đầy đủ
ULTRA_ENGINE.md          ← Chi tiết Ultra Engine
START_HERE.md            ← Quick start
```

## 💡 TIPS

1. **Lần đầu chạy Ultra**: Mất 5-10 phút tải models
2. **Có GPU**: Tự động nhanh hơn 5-10x
3. **Camera real-time**: Dùng Enhanced mode
4. **Batch nhiều ảnh**: Dùng Ultra mode
5. **Điều chỉnh threshold**: Slider trong app

---

**Khuyến nghị**: Chạy `test_ultra.bat` trước để xem kết quả!
