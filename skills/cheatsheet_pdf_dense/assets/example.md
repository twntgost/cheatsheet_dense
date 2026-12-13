::: page
## 示例：Buck 稳态
```
V_g = 48 V, V = 12 V, f_s = 100 kHz, R = 2.5 Ω
```
$$V=DV_g,\quad I_L=\frac{V}{R},\quad \Delta i=\frac{(V_g-V)DT_s}{2L}$$
![示例：Buck 两状态](figs/example.svg)

| 量 | 值 |
|---|---|
| $D$ | 0.25 |
| $I_L$ | 4.8 A |
| $\Delta i$ | 0.96 A（峰值） |

**题**：求 $L$ 使 $\Delta i=20\%I_L$。
**解**：$L=\frac{(V_g-V)DT_s}{2\Delta i}=\frac{36(0.25)(10\mu s)}{1.92}=46.9\mu H$。
:::

::: page
## 示例：反激 DCM
$$K=\frac{2L_mn^2}{RT_s},\quad \frac{V}{V_g}=\frac{nD}{\sqrt K},\quad D_2=\sqrt K$$
**题**：$V_g=48V,V=12V,n=0.375,f_s=100kHz,L_m=100\mu H,R=10\Omega$，判断 CCM/DCM。
**解**：$K=\frac{2(100\mu)(0.375^2)}{10(10\mu)}=0.281$；$(1-D)^2=(0.6)^2=0.36$；$K<0.36$ → DCM。
:::
