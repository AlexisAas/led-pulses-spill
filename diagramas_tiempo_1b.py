import numpy as np
import matplotlib.pyplot as plt


VCC1 = 5.0
VCC_FF = 3.0
R1 = 75000
C8 = 10e-9
R4 = 10
C9 = 22e-12

T555 = 1.1 * R1 * C8 * 1000
tau = R4 * C9 * 1e9

print("Duracion de Out_555 =", round(T555, 3), "ms")
print("tau = R4*C9 =", round(tau, 3), "ns")

t = np.linspace(0, 5, 20000)

t_disparos = [1.0, 1.4, 3.0]
ancho_trig = 0.1

TRIG = np.ones(len(t)) * VCC1
for td in t_disparos:
    TRIG[(t >= td) & (t < td + ancho_trig)] = 0

OUT555 = np.zeros(len(t))
fin_pulso = -1
for td in t_disparos:
    if td > fin_pulso:
        OUT555[(t >= td) & (t < td + T555)] = VCC1
        fin_pulso = td + T555

fig, ax = plt.subplots(2, 1, figsize=(9, 5), sharex=True)

ax[0].plot(t, TRIG, 'b')
ax[0].axhline(VCC1 / 3, color='gray', linestyle='--')
ax[0].text(4.1, VCC1 / 3 + 0.2, '$V_{CC}/3$', color='gray')
ax[0].text(1.45, 2.5, 'disparo ignorado', color='r')
ax[0].set_ylabel('TRIG [V]')
ax[0].set_ylim(-0.5, 6)
ax[0].grid()

ax[1].plot(t, OUT555, 'g')
ax[1].annotate('', xy=(1.0, 5.4), xytext=(1.0 + T555, 5.4),
               arrowprops=dict(arrowstyle='<->'))
ax[1].text(1.0, 5.6, 't = 1,1 R1 C8 = ' + str(round(T555, 3)) + ' ms')
ax[1].set_ylabel('Out_555 [V]')
ax[1].set_xlabel('Tiempo [ms]')
ax[1].set_ylim(-0.5, 7)
ax[1].grid()

fig.suptitle('Disparo TRIG y salida del 555')
plt.tight_layout()
plt.show()

tn = np.linspace(-2, 12, 20000)

t_pd_clk = 2.5
t_pd_clr = 2.5
umbral = VCC_FF / 2 

t_sube = t_pd_clk
t_cruce = t_sube + tau * np.log(2)
t_baja = t_cruce + t_pd_clr

CLK = np.where(tn >= 0, VCC1, 0)

Q = np.where((tn >= t_sube) & (tn < t_baja), VCC_FF, 0)

QN = VCC_FF - Q

VCLR = np.ones(len(tn)) * VCC_FF
descarga = (tn >= t_sube) & (tn < t_baja)
VCLR[descarga] = VCC_FF * np.exp(-(tn[descarga] - t_sube) / tau)
v_min = VCC_FF * np.exp(-(t_baja - t_sube) / tau)
carga = tn >= t_baja
VCLR[carga] = VCC_FF - (VCC_FF - v_min) * np.exp(-(tn[carga] - t_baja) / tau)

fig, ax = plt.subplots(4, 1, figsize=(9, 8), sharex=True)

ax[0].plot(tn, CLK, 'g')
ax[0].set_ylabel('Out_555\n(CLK) [V]')
ax[0].set_ylim(-0.5, 6)

ax[1].plot(tn, QN, 'm')
ax[1].set_ylabel('$\\overline{Q}$ [V]')
ax[1].set_ylim(-0.5, 4)

ax[2].plot(tn, VCLR, 'c')
ax[2].axhline(umbral, color='gray', linestyle='--')
ax[2].text(9, umbral + 0.15, 'umbral CLR', color='gray')
ax[2].set_ylabel('CLR [V]')
ax[2].set_ylim(-0.5, 4)

ax[3].plot(tn, Q, 'r')
ax[3].annotate('', xy=(t_sube, 3.4), xytext=(t_baja, 3.4),
               arrowprops=dict(arrowstyle='<->'))
ax[3].text(t_sube, 3.55, 'pulso Out_FF')
ax[3].set_ylabel('Q = Out_FF [V]')
ax[3].set_xlabel('Tiempo desde el flanco de Out_555 [ns]')
ax[3].set_ylim(-0.5, 4.3)

for i in range(4):
    ax[i].axvline(0, color='k', linestyle=':')
    ax[i].axvline(t_sube, color='k', linestyle=':')
    ax[i].axvline(t_baja, color='k', linestyle=':')
    ax[i].grid()

ax[0].text(0.1, 4.0, '1) flanco\nde subida', fontsize=8)
ax[1].text(t_sube + 0.1, 1.5, '2) Q sube,\n$\\overline{Q}$ baja', fontsize=8)
ax[2].text(t_sube + 0.4, 0.3, '3) C9 se descarga por R4', fontsize=8)
ax[3].text(t_baja + 0.1, 1.5, '4) CLR resetea:\nQ vuelve a 0', fontsize=8)

fig.suptitle('Formación del pulso en el flip-flop (retardos ilustrativos)')
plt.tight_layout()
plt.show()