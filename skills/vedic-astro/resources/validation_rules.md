# 16 条校验规则

## 基础一致性
1. SAV 总和 = 337
2. BAV 行常量：
   Sun=48 Moon=49 Mars=39 Mercury=54 Jupiter=56 Venus=52 Saturn=39 Lagna=49
3. 行星完整性：9颗行星 + Lagna
4. 度数唯一性：若完全同度需标注合相
5. Rahu-Ketu 对冲：约 180°（容差 ±1°）
6. 逆行合法性：Sun/Moon 不逆；Ra/Ke 通常逆

## 额外物理与状态
7. 燃烧：
   Moon<12, Mars<17, Mercury<14(逆12), Jupiter<11, Venus<10(逆8), Saturn<15
8. 行星战争：Sun/Moon/Ra/Ke 之外任意两星 <1°
9. Ayanamsa 一致性：默认 Lahiri，若非 Lahiri 必须提示风险
10. Lagna 边界检查：Sandhi / Gandanta
11. 盈月 / 亏月：Moon-Sun 差值判定

## 映射与顺序
12. Nakshatra ↔ 度数一致
13. Chara Karaka 排序正确
14. Dasha 年限常数正确
15. D9 公式交叉验证
16. 分盘 Ra-Ke 规则正确（D1/D9 对宫，D5 同宫）

## 使用原则
- 自动生成数据也要过校验
- 不通过时优先标红并降置信，不要假装没问题
- 低置信数据可以要求用户补 PDF / 截图 / JHora 复制文本
