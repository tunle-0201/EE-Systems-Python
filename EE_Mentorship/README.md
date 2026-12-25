# 📁 EE Mentorship — Danh Mục Phân Loại 10 Thư Mục Chuyên Ngành

Tài liệu lộ trình chi tiết từng bài (`Bài 1 -> Bài 368`, **376 bài học & 93 chuyên đề**): xem [MISSING_LESSONS_ROADMAP.md](MISSING_LESSONS_ROADMAP.md).

| Thư mục | Phạm vi Kỹ thuật (Engineering Domain) | Các phân hệ tiêu biểu (Prefixes) | Số file |
| :--- | :--- | :--- | :---: |
| [`01_Core_Systems_RTOS_and_Firmware/`](01_Core_Systems_RTOS_and_Firmware/) | Lập trình hệ thống thuần Python, OOP phần cứng, FreeRTOS, DMA/SPI/NVIC, Dual-Bank Bootloader OTA, Bộ nhớ nhúng & DSA | `milestone_*`, `game_*`, `smart_*`, `rtos_*`, `dma_*`, `boot_*`, `dsa_*`, `mem_edge_*allocator/pool*` | 41 |
| [`02_AI_Accelerators_ML_and_Computer_Vision/`](02_AI_Accelerators_ML_and_Computer_Vision/) | Machine Learning, Deep Learning Autograd, OpenCV, NPU Systolic Array, TPU INT4/INT8 & Thị giác sự kiện Neuromorphic DVS/SNN | `ml_*`, `cv_*`, `npu_*`, `tpu_*`, `hw_*`, `dvs_*`, `snn_*`, `neuromorphic_*` | 61 |
| [`03_Chip_Architecture_Memory_and_Interconnects/`](03_Chip_Architecture_Memory_and_Interconnects/) | Kiến trúc SoC 2D NoC MESI & UCIe, PCIe Gen4/Gen6 PAM4 Flit, CXL 3.0, SerDes 64G DFE, ADPLL, LPDDR5X/HBM3e, DFT JTAG Shmoo & HFT | `noc_*`, `pcie_*`, `pcie6_*`, `cxl_*`, `serdes_*`, `adpll_*`, `lpddr5_*`, `mem_edge_lpddr5x*`, `dft_*`, `hft_*` | 36 |
| [`04_Power_Electronics_VRM_and_Thermal/`](04_Power_Electronics_VRM_and_Thermal/) | Ma sát/backlash, Trục đàn hồi/cộng hưởng, Servo vị trí/homing, Servo PMSM d–q & DC bus tái sinh, Đo dòng shunt AFE & cửa sổ PWM, Nguồn đa pha 1000A VRM & AVP, PDN Integrity & DVFS, USB-PD 3.1 EPR 240W & 4-Switch Buck-Boost, SiC/GaN 800V Inverter & MPPT, 800V EV BMS, FOC/MTPA & Quản lý nhiệt RC | `play_*`, `flex_*`, `axis_*`, `servo_*`, `current_*`, `vrm_*`, `pdn_*`, `usbpd_*`, `power_*`, `bms_*`, `foc_*`, `thermal_*` | 61 |
| [`05_RF_Wireless_Radar_and_Satellite_Comms/`](05_RF_Wireless_Radar_and_Satellite_Comms/) | Viễn thông vô tuyến SDR/Smith/TDR/SAR, RF PA CFR/DPD/Envelope Tracking, UWB IEEE 802.15.4z, GNSS L1/L5 & RTK Centimet, Radar & Satcom | `rf_*`, `rfpa_*`, `uwb_*`, `gnss_*`, `radar_*`, `track_*`, `satcom_*` | 36 |
| [`06_Optical_Photonics_LiDAR_and_Camera_ISP/`](06_Optical_Photonics_LiDAR_and_Camera_ISP/) | Silicon Photonics MZM/MRR/CPO, Quang không gian Starlink FSO, LiDAR OPA/FMCW/SPAD, Cảm biến CMOS 4T-PPD & ISP 5-Line, MIPI CSI-2 | `siph_*`, `fso_*`, `optics_*`, `lidar_*`, `isp_*`, `mipi_*` | 28 |
| [`07_Mixed_Signal_Audio_and_Precision_Actuators/`](07_Mixed_Signal_Audio_and_Precision_Actuators/) | Pt100/RTD 3-wire & tự nung, Strain Gauge/Load Cell, ADC ratiometric & hiệu chuẩn nhiệt, ADC/DAC Tín hiệu hỗn hợp, Cảm ứng điện dung PCAP I/Q & Water Rejection, Âm thanh I2S/PDM-CIC/Beamforming, DSP FIR/FFT/ANC, EMC, Haptics LRA Back-EMF & OIS VCM | `rtd_*`, `strain_*`, `mixed_*`, `touch_*`, `audio_*`, `dsp_*`, `emc_*`, `haptic_*` | 36 |
| [`08_Robotics_Autonomous_Driving_and_Control/`](08_Robotics_Autonomous_Driving_and_Control/) | Launch latency/actual-start gate, Resampled clock/start confirmation, Monotonic events/budgeted drain, Bounded FIFO/start admission, Generation handles/slot reuse, Request lifecycle/cancellation, Completion deadline/result gate, Evidence identity/freshness, Calibration lifetime/drift/repetition, Pulse timing/clock-aware health, Timestamp bounds/calibration gate, Step tau calibration/model check, AFE ramp settling/calibrated ESR, Pulse C/ESR identification/health bounds, ESR hold-up/corner screening, Hold-up energy/power-good/last-gasp commit, NOR journal/power-cut recovery, Bounded logger/UART backpressure/fault window, CRC telemetry/stream/timeline, Timer wrap/deadline/command lease, Fixed-point PI/ADC quantization, Discrete PI/Schur screening, Online RLS/excitation/CUSUM, Nhận dạng actuator PRBS/ARX, Sample delay/actuator lag/mất dữ liệu, Điều khiển lực tiếp xúc/BE admittance, Robot Ackermann/Admittance/DOB, Encoder A/B/Z & Sin/Cos, BiSS-C SCD CRC-6, EtherCAT DC, MPC Starship/FSD, Sensor Fusion, Mapping, ISO 26262 ASIL-D, CAN-FD & TSN | `launch_*`, `resample_*`, `event_*`, `dispatch_*`, `recycle_*`, `lifecycle_*`, `completion_*`, `evidence_*`, `session_*`, `pulsetime_*`, `timecal_*`, `cal_*`, `afe_*`, `pulse_*`, `esr_*`, `hold_*`, `persist_*`, `log_*`, `trace_*`, `runtime_*`, `fixed_*`, `loop_*`, `online_*`, `ident_*`, `latency_*`, `contact_*`, `robotics_*`, `encoder_*`, `ethercat_*`, `mpc_*`, `fusion_*`, `grid_*`, `safety_*`, `can_*`, `tsn_*` | 158 |
| [`09_Aerospace_Spacecraft_and_Avionics/`](09_Aerospace_Spacecraft_and_Avionics/) | Điều khiển tư thế vệ tinh CubeSat ADCS, Định vị quán tính 6-DOF INS/ES-EKF, MIL-STD-1553B & ARINC 429, SpaceWire/SpaceFibre, HIL | `adcs_*`, `ins_*`, `avionics_*`, `spacewire_*`, `spacefibre_*`, `hil_*` | 20 |
| [`10_Hardware_Security_PQC_and_Fault_Tolerance/`](10_Hardware_Security_PQC_and_Fault_Tolerance/) | Mật mã hậu lượng tử PQC FIPS 203 ML-KEM/NTT/DPA, Bảo mật AES-GCM/ECDSA/SHA3 & Máy tính bay chống bức xạ TMR Byzantine | `pqc_*`, `crypto_*`, `tmr_*` | 16 |
| [`drone_system/`](drone_system/) | Gói phần mềm điều khiển Drone hoàn chỉnh (Module F & Kiem thu Pytest) | `engine.py`, `protocol.py`, `flight_controller_capstone.py` | 7 |

> **Lưu ý khi chạy các bài Capstone có `import` chéo:** Tất cả các module phụ thuộc nhau đã được xếp chung trong cùng một thư mục chuyên ngành, nên bạn chạy trực tiếp bằng `python EE_Mentorship/<Thu_muc>/<ten_file>.py` là hoạt động ngay 100%!

## Chuyên đề BQ — Encoder & phản hồi góc khớp robot (20/11/2026)

Học theo thứ tự hộp công cụ, bài tập tự làm, phân tích lỗi và demo trong từng file:

1. [Bài 220 — A/B/Z quadrature x4](08_Robotics_Autonomous_Driving_and_Control/encoder_edge_quadrature_abz.py): đếm đa vòng, đảo chiều, homing và phát hiện mất cạnh.
2. [Bài 221 — Hiệu chuẩn sin/cos](08_Robotics_Autonomous_Driving_and_Control/encoder_edge_sincos_calibration.py): bù offset/gain, `atan2`, kiểm tra biên độ và unwrap qua 360 deg.
3. [Bài 222 — BiSS-C SCD CRC-6](08_Robotics_Autonomous_Driving_and_Control/encoder_edge_bissc_crc6.py): profile dữ liệu 18-bit + status + CRC đảo, kiểm tra lỗi từng bit. Mô phỏng kênh SCD, chưa triển khai full BiSS master.
4. [Bài 223 — Robot joint feedback capstone](08_Robotics_Autonomous_Driving_and_Control/encoder_edge_robot_joint_feedback_capstone.py): so sánh hai kênh tại 1 kHz, chặn mẫu lỗi, watchdog 5 ms và chốt lỗi encoder kẹt/mất cạnh.

Chạy capstone từ thư mục gốc repo:

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/encoder_edge_robot_joint_feedback_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử BQ](../tests/test_encoder_bq.py) dùng thư viện chuẩn Python; kiểm tra CRC bằng phép chia đa thức độc lập, đảo chiều/qua vòng và các tình huống lỗi. Các kết quả là mô phỏng; cổng torque Boolean chưa phải cơ chế STO phần cứng.

## Chuyên đề BR — Strain gauge & cảm biến lực kẹp robot (21/11/2026)

Mỗi bài bắt đầu bằng hộp công cụ và phép tính, sau đó là bài tập tự làm, phân tích lỗi và demo chạy được:

1. [Bài 224 — Cầu Wheatstone full-bridge](07_Mixed_Signal_Audio_and_Precision_Actuators/strain_edge_wheatstone_bridge.py): gauge factor, điện trở 350 ohm, strain và độ nhạy 2 mV/V ở 100 N.
2. [Bài 225 — ADC ratiometric & bộ lọc 50/60 Hz](07_Mixed_Signal_Audio_and_Precision_Actuators/strain_edge_ratiometric_adc_filter.py): lượng tử hóa bipolar 24-bit lý tưởng, PGA x128, hai FIR moving average và trễ nhóm 17.5 ms.
3. [Bài 226 — Hiệu chuẩn zero/span theo nhiệt](07_Mixed_Signal_Audio_and_Precision_Actuators/strain_edge_temperature_calibration.py): tải chuẩn 0/80 N ở 20/50 degC, nội suy zero và span riêng, kiểm tra tải chưa dùng để fit.
4. [Bài 227 — Robot gripper force capstone](07_Mixed_Signal_Audio_and_Precision_Actuators/strain_edge_robot_gripper_force_capstone.py): pipeline RAW 1200 Hz -> kết quả 100 Hz, nhánh kiểm tra quá tải trước FIR, phát hiện bão hòa ADC, diagnostic cảm biến và watchdog 5 ms.

```bash
python EE_Mentorship/07_Mixed_Signal_Audio_and_Precision_Actuators/strain_edge_robot_gripper_force_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử BR](../tests/test_strain_br.py) có **25 tests**, cùng 23 tests BQ tạo thành **48 tests**. Mô hình lý tưởng chỉ minh họa vật lý và xử lý tín hiệu; chưa mô phỏng nhiễu thực của ADC, cơ cấu kẹp hay mạch STO. Tài liệu gốc: [TI Bridge Measurements](https://www.ti.com/lit/an/sbaa532a/sbaa532a.pdf), [NI Full-Bridge Type I](https://www.ni.com/docs/en-US/bundle/ni-daqmx/page/full1.html).

## Chuyên đề BS — Pt100/RTD & giám sát nhiệt cuộn dây robot (22/11/2026)

Mỗi bài có hộp công cụ và phép tính trước code, bài tập tự làm, phân tích biên và demo:

1. [Bài 228 — Pt100 Callendar–Van Dusen](07_Mixed_Signal_Audio_and_Precision_Actuators/rtd_edge_pt100_callendar_van_dusen.py): đặc tính danh định -200..850 degC, số hạng bổ sung khi nhiệt độ âm và nghịch đảo bằng chia đôi.
2. [Bài 229 — RTD 3-wire ratiometric](07_Mixed_Signal_Audio_and_Precision_Actuators/rtd_edge_three_wire_ratiometric.py): mô hình MUX hai pha, bù điện trở dây cân bằng, sai số dây lệch và tham chiếu điện trở.
3. [Bài 230 — Tự nung & dòng kích xung](07_Mixed_Signal_Audio_and_Precision_Actuators/rtd_edge_self_heating_pulsed_excitation.py): mô hình RC nhiệt, công suất I^2*R, duty 10% và sai số cuối khoảng ON.
4. [Bài 231 — Robot winding thermal capstone](07_Mixed_Signal_Audio_and_Precision_Actuators/rtd_edge_robot_winding_thermal_capstone.py): đo 10 Hz, hysteresis giảm dòng 90/85 degC, chốt quá nhiệt 120 degC, timestamp lúc đo, phát hiện replay và watchdog 250 ms.

```bash
python EE_Mentorship/07_Mixed_Signal_Audio_and_Precision_Actuators/rtd_edge_robot_winding_thermal_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử BS](../tests/test_rtd_bs.py) bổ sung **28 tests**, tổng **76 tests BQ+BR+BS**. Sai số số học/ADC trong demo không đại diện độ chính xác Pt100 thực; mô hình chưa có diagnostic đứt dây phần cứng, FOC, hotspot cuộn dây hay STO. Nguồn: [TI RTD Measurements](https://www.ti.com/lit/an/sbaa275a/sbaa275a.pdf), [ADI CN-0383](https://www.analog.com/media/en/reference-design-documentation/reference-designs/cn0383.pdf).

## Chuyên đề BT — Shunt current AFE & vòng dòng rotor đứng yên (23/11/2026)

Mỗi bài đi từ hộp công cụ và công thức đến bài tập tự làm, phân tích biên rồi demo:

1. [Bài 232 — Shunt AFE & hiệu chuẩn](04_Power_Electronics_VRM_and_Thermal/current_edge_shunt_afe_calibration.py): shunt 1 milliohm, khuếch đại x50, ADC 12-bit bipolar qua bias giữa thang, hiệu chuẩn gain/offset và bù TCR.
2. [Bài 233 — Cửa sổ lấy mẫu PWM](04_Power_Electronics_VRM_and_Thermal/current_edge_pwm_sampling_windows.py): tính trigger cho hai shunt low-side, xét deadtime, amplifier settling và aperture ADC tại 20 kHz.
3. [Bài 234 — Dựng dòng pha thứ ba](04_Power_Electronics_VRM_and_Thermal/current_edge_two_shunt_reconstruction.py): `ic=-ia-ib`, Clarke alpha/beta, kiểm tra cửa sổ/ADC. Tổng ba dòng bằng 0 sau phép dựng không phải phép kiểm tra sensor độc lập.
4. [Bài 235 — Current-loop capstone](04_Power_Electronics_VRM_and_Thermal/current_edge_motor_current_loop_capstone.py): PI có anti-windup trên plant RL hai trục, lệnh `0 -> 8 -> -5 A`, fault chốt khi sai cửa sổ, mất cycle hoặc quá dòng.

```bash
python EE_Mentorship/04_Power_Electronics_VRM_and_Thermal/current_edge_motor_current_loop_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử BT](../tests/test_current_bt.py) bổ sung **24 tests**, tổng **100 tests BQ+BR+BS+BT**. Capstone dùng plant averaged khi rotor đứng yên, chưa có back-EMF, rotor motion, ripple, full PMSM FOC hay comparator bảo vệ phần cứng. Nguồn: [TI Current Sensing](https://www.ti.com/lit/an/slyt762/slyt762.pdf), [Microchip AN1299](https://ww1.microchip.com/downloads/en/AppNotes/01299A.pdf).

## Chuyên đề BU — Servo PMSM quay & năng lượng tái sinh (24/11/2026)

Bộ mở rộng hôm nay gồm **5 bài nền tảng + 1 capstone**, mỗi bài có hộp công cụ, bài tập tự làm, tình huống biên và demo:

1. [Bài 236 — Plant PMSM d–q](04_Power_Electronics_VRM_and_Thermal/servo_edge_pmsm_dq_plant.py): phương trình điện–cơ, back-EMF, torque, pole pairs, tích phân RK4 và năng lượng lưu trữ.
2. [Bài 237 — Giới hạn vector điện áp](04_Power_Electronics_VRM_and_Thermal/servo_edge_voltage_circle_limiter.py): vòng tròn điện áp phụ thuộc bus, giữ hướng vector thay vì kẹp riêng từng trục.
3. [Bài 238 — Tốc độ từ encoder](04_Power_Electronics_VRM_and_Thermal/servo_edge_encoder_speed_estimator.py): mã góc 16-bit, wrap hai chiều, đạo hàm góc và LPF, kiểm tra giới hạn lấy mẫu.
4. [Bài 239 — PI tốc độ/dòng nhiều vòng](04_Power_Electronics_VRM_and_Thermal/servo_edge_cascaded_pi_controller.py): vòng tốc độ 1 kHz, dòng 20 kHz, feedforward và anti-windup sau giới hạn vector.
5. [Bài 240 — DC link tái sinh](04_Power_Electronics_VRM_and_Thermal/servo_edge_regenerative_dc_link.py): năng lượng tụ, nguồn chỉ cấp điện, chopper điện trở có hysteresis và tình huống brake hỏng.
6. [Bài 241 — Robot axis drive capstone](04_Power_Electronics_VRM_and_Thermal/servo_edge_robot_axis_drive_capstone.py): tăng tốc, đảo chiều, tải thay đổi, hãm tái sinh, giới hạn dòng và lỗi chốt.

```bash
python EE_Mentorship/04_Power_Electronics_VRM_and_Thermal/servo_edge_robot_axis_drive_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử BU](../tests/test_servo_bu.py) có **27 tests mới**, tổng **127 tests BQ–BU**. Đây là mô hình averaged d–q với id/iq lý tưởng; chưa triển khai lấy mẫu abc/Park, gate PWM, sensorless observer, field weakening hay STO phần cứng. Nguồn: [NASA PMSM model](https://ntrs.nasa.gov/api/citations/20210025115/downloads/PMSM_v6.pdf), [TI Motor Control Compendium](https://www.ti.com/download/trng/docs/c2000/TI_MotorControlCompendium_2010.pdf).

## Chuyên đề BV — Servo vị trí, homing & quỹ đạo quintic (25/11/2026)

**5 bài nền tảng + 1 capstone**, tiếp nối plant và các vòng PI của BU. Mỗi bài có hộp công cụ, bài tập, phân tích biên và demo:

1. [Bài 242 — Quỹ đạo quintic](04_Power_Electronics_VRM_and_Thermal/axis_edge_quintic_motion_profile.py): rest-to-rest, đạo hàm giải tích và chọn thời gian để giữ giới hạn vận tốc/gia tốc/jerk.
2. [Bài 243 — Homing state machine](04_Power_Electronics_VRM_and_Thermal/axis_edge_homing_state_machine.py): seek, backoff, tiếp cận chậm, debounce, offset encoder, timeout và giới hạn hành trình raw.
3. [Bài 244 — Vòng vị trí](04_Power_Electronics_VRM_and_Thermal/axis_edge_position_velocity_cascade.py): P vị trí cộng velocity feedforward, tạo lệnh cho vòng tốc độ và clamp đơn vị rad/s.
4. [Bài 245 — Bù mô-men](04_Power_Electronics_VRM_and_Thermal/axis_edge_acceleration_feedforward.py): quán tính, ma sát nhớt, tải ước lượng và đổi torque sang dòng iq.
5. [Bài 246 — Motion supervisor](04_Power_Electronics_VRM_and_Thermal/axis_edge_motion_supervisor.py): homing bắt buộc, soft limits, following error kéo dài, thời gian settling và lỗi chốt.
6. [Bài 247 — Robot positioning capstone](04_Power_Electronics_VRM_and_Thermal/axis_edge_robot_positioning_capstone.py): home bằng fixture động học, rồi điều khiển PMSM tới `+0.6` và `-0.4 rad`; so sánh bù mô-men và thử kẹt trục lý tưởng.

```bash
python EE_Mentorship/04_Power_Electronics_VRM_and_Thermal/axis_edge_robot_positioning_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử BV](../tests/test_axis_bv.py) bổ sung **22 tests**, tổng **149 tests BQ–BV**. Homing là fixture động học; plant PMSM chỉ chạy sau homing. Chưa có geartrain, contact mechanics, AFE/PWM, brake hoặc STO phần cứng. Nguồn: [Modern Robotics time scaling](https://modernrobotics.northwestern.edu/nu-gm-book-resource/9-1-and-9-2-point-to-point-trajectories-part-2-of-2/), [Beckhoff homing](https://download.beckhoff.com/download/document/automation/twincat3/TF5200_homing_en.pdf).

## Chuyên đề BW — Trục đàn hồi & cộng hưởng cơ học (26/11/2026)

**4 bài nền tảng + 1 capstone**, đi từ plant đến nhận dạng, lọc và feedback:

1. [Bài 248 — Plant hai quán tính](04_Power_Electronics_VRM_and_Thermal/flex_edge_two_inertia_plant.py): motor/load, trục lò xo–damper, RK4, tần số mode và năng lượng.
2. [Bài 249 — Nhận dạng ringdown](04_Power_Electronics_VRM_and_Thermal/flex_edge_ringdown_identification.py): trích đỉnh rung tắt dần để ước lượng tần số và damping ratio.
3. [Bài 250 — Bộ lọc notch](04_Power_Electronics_VRM_and_Thermal/flex_edge_notch_filter.py): biquad RBJ, gain DC, tần số notch, đáp ứng sai tần số và state của IIR.
4. [Bài 251 — Giảm rung hai encoder](04_Power_Electronics_VRM_and_Thermal/flex_edge_dual_encoder_damping.py): feedback vận tốc tương đối, clamp torque và guard chốt lỗi xoắn/cảm biến/cycle.
5. [Bài 252 — Flexible transmission capstone](04_Power_Electronics_VRM_and_Thermal/flex_edge_robot_transmission_capstone.py): so baseline với notch kết hợp relative damping và chèn lỗi offset encoder load.

```bash
python EE_Mentorship/04_Power_Electronics_VRM_and_Thermal/flex_edge_robot_transmission_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử BW](../tests/test_flex_bw.py) bổ sung **17 tests**, tổng **166 tests BQ–BW**. Torque sinusoid tại mode cộng hưởng là tín hiệu chèn có chủ đích; so sánh thay đổi cả notch và relative damping. Chưa có PMSM, backlash, gear ratio, delay hay STO phần cứng. Nguồn: [W3C Audio EQ Cookbook](https://www.w3.org/TR/audio-eq-cookbook/), [Kollmorgen resonance tuning](https://www.kollmorgen.com/sites/default/files/AKD%20Tuning%20Guide.pdf).

## Chuyên đề BX — Ma sát, backlash & trục đảo chiều (27/11/2026)

**3 bài nền tảng + 1 capstone**, mỗi bài có hộp công cụ, bài tập tự làm, phân tích biên và demo:

1. [Bài 253 — Plant stick-slip](04_Power_Electronics_VRM_and_Thermal/play_edge_stick_slip_axis.py): static/Coulomb/viscous friction, nghiệm trượt giải tích và xử lý sự kiện dừng hoặc đổi chiều trong một bước thời gian.
2. [Bài 254 — Backlash play operator](04_Power_Electronics_VRM_and_Thermal/play_edge_backlash_operator.py): độ rơ có nhớ, giữ đầu ra khi đảo chiều và phân biệt với deadzone tĩnh.
3. [Bài 255 — Bù đảo chiều](04_Power_Electronics_VRM_and_Thermal/play_edge_reversal_compensator.py): offset bù backlash có giới hạn tốc độ, giữ hướng khi dừng và friction feedforward mượt.
4. [Bài 256 — Reversing-axis capstone](04_Power_Electronics_VRM_and_Thermal/play_edge_reversing_axis_capstone.py): theo quỹ đạo `0 -> +0.3 -> -0.2 rad`, so baseline/bù kết hợp và chèn lỗi encoder tải.

```bash
python EE_Mentorship/04_Power_Electronics_VRM_and_Thermal/play_edge_reversing_axis_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử BX](../tests/test_play_bx.py) bổ sung **15 tests**, tổng **181 tests BQ–BX**. Backlash là mô hình tín hiệu massless, chưa có truyền mô-men phản lực, contact energy, gear tooth forces hay PMSM/STO. Bù kết hợp không đảm bảo sai số bằng 0 hoặc cải thiện trên mọi phần cứng. Nguồn: [MathWorks rotational friction](https://www.mathworks.com/help/simscape/ref/rotationalfriction.html), [MathWorks backlash](https://www.mathworks.com/help/simulink/slref/backlash.html), [Kollmorgen feedforward](https://webhelp.kollmorgen.com/essentials/English/Content/Tuning/Determining-FeedForwards.htm).

## Chuyên đề BY — Tiếp cận bề mặt & giữ lực tiếp xúc (28/11/2026)

**7 bài nền tảng + 1 capstone**, bổ sung phiên bản mô-đun có kiểm chứng rời rạc cho các bài admittance trước đây:

1. [Bài 257 — Unilateral wall](08_Robotics_Autonomous_Driving_and_Control/contact_edge_unilateral_wall.py): Kelvin–Voigt 1D, dấu reaction force, separation và năng lượng đàn hồi.
2. [Bài 258 — Cảm biến lực](08_Robotics_Autonomous_Driving_and_Control/contact_edge_force_sensor_calibration.py): ADC 16-bit, hai điểm hiệu chuẩn, clipping và timestamp lúc đo.
3. [Bài 259 — Contact FSM](08_Robotics_Autonomous_Driving_and_Control/contact_edge_contact_state_machine.py): approach/regulate, hai ngưỡng hysteresis, dwell khi chạm hoặc mất tiếp xúc.
4. [Bài 260 — PI lực ra vận tốc](08_Robotics_Autonomous_Driving_and_Control/contact_edge_force_pi_velocity.py): dấu feedback, velocity clamp, conditional anti-windup và bumpless reset.
5. [Bài 261 — Backward Euler admittance](08_Robotics_Autonomous_Driving_and_Control/contact_edge_backward_euler_admittance.py): giải đồng thời mass/damper/spring rời rạc, không clamp nội bộ.
6. [Bài 262 — Discrete energy observer](08_Robotics_Autonomous_Driving_and_Control/contact_edge_discrete_energy_observer.py): input work, storage change, damping vật lý và numerical dissipation của virtual BE subsystem.
7. [Bài 263 — Force supervisor](08_Robotics_Autonomous_Driving_and_Control/contact_edge_force_supervisor.py): tuổi mẫu, replay, timeout, ADC clip và ngưỡng force/travel/velocity.
8. [Bài 264 — Surface-force capstone](08_Robotics_Autonomous_Driving_and_Control/contact_edge_robot_surface_force_capstone.py): tiếp cận rồi giữ 10 N bằng PI hoặc admittance; đổi độ cứng và chèn frame cũ.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/contact_edge_robot_surface_force_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử BY](../tests/test_contact_by.py) bổ sung **29 tests**, tổng **210 tests BQ–BY**. Actuator vận tốc lý tưởng, chưa có motor inertia/servo lag, 6D hybrid projection hay STO. Energy identity chỉ áp dụng virtual BE trước clamp, không là chứng nhận passivity của toàn robot. Nguồn: [Modern Robotics force control](https://modernrobotics.northwestern.edu/nu-gm-book-resource/11-5-force-control/), [ROS 2 admittance](https://control.ros.org/rolling/doc/ros2_controllers/admittance_controller/doc/userdoc.html).

## Chuyên đề BZ — Vòng lực có trễ, jitter & mất gói (29/11/2026)

**4 bài nền tảng + 1 capstone**, bổ sung transport delay và actuator lag cho mô hình tiếp xúc BY:

1. [Bài 265 — Kênh timestamp/delay](08_Robotics_Autonomous_Driving_and_Control/latency_edge_timestamp_channel.py): hàng đợi heap có capacity, coalescing, reorder và giữ nguyên thời điểm acquisition.
2. [Bài 266 — Actuator velocity lag](08_Robotics_Autonomous_Driving_and_Control/latency_edge_velocity_lag.py): nghiệm ZOH chính xác của vận tốc và vị trí, cùng quãng đường còn đi sau lệnh zero.
3. [Bài 267 — Lọc mẫu lực mới](08_Robotics_Autonomous_Driving_and_Control/latency_edge_force_sample_filter.py): LPF dùng khoảng acquisition không đều, giữ mẫu ZOH và theo dõi tuổi mẫu.
4. [Bài 268 — Slew/stop policy](08_Robotics_Autonomous_Driving_and_Control/latency_edge_loss_stop_policy.py): timeout acquisition chốt, giảm command có giới hạn tốc độ và phân biệt ngừng regulation với actuator đã dừng.
5. [Bài 269 — Delayed-force capstone](08_Robotics_Autonomous_Driving_and_Control/latency_edge_delayed_force_capstone.py): so gain trên cùng delay/jitter/lag và thử mất packet kèm stop-tail.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/latency_edge_delayed_force_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử BZ](../tests/test_latency_bz.py) bổ sung **19 tests**, tổng **229 tests BQ–BZ**. Kênh và dropout là kịch bản deterministic; actuator là surrogate vận tốc, không motor torque/force balance. Command ramp không phải STO và vẫn có dịch chuyển sau fault. Nguồn: [MathWorks delay systems](https://www.mathworks.com/help/control/ug/analyzing-control-systems-with-delays.html), [MathWorks ZOH](https://www.mathworks.com/help/control/ug/continuous-discrete-conversion-methods.html).

## Chuyên đề CA — Nhận dạng actuator từ PRBS & ARX (30/11/2026)

**3 bài nền tảng + 1 capstone**, chuyển từ dùng tham số giả định sang fit và kiểm chứng mô hình trên dữ liệu mô phỏng:

1. [Bài 270 — PRBS excitation](08_Robotics_Autonomous_Driving_and_Control/ident_edge_prbs_excitation.py): LFSR 7-bit, chu kỳ 127 bit, sample hold và biên độ có giới hạn; chỉ tạo waveform offline.
2. [Bài 271 — ARX least squares](08_Robotics_Autonomous_Driving_and_Control/ident_edge_arx_least_squares.py): hệ 3 tham số a/b/c, scaling, pivoting, kiểm tra rank và đổi pole sang tau/gain/offset.
3. [Bài 272 — Chọn delay bằng validation](08_Robotics_Autonomous_Driving_and_Control/ident_edge_delay_model_selection.py): fit riêng trên training, free-run validation và giữ test ngoài quá trình chọn model.
4. [Bài 273 — Actuator identification capstone](08_Robotics_Autonomous_Driving_and_Control/ident_edge_actuator_identification_capstone.py): plant lag BZ có gain/delay/bias/noise, train/validation PRBS và test với tổng sine chưa dùng để fit/chọn delay.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/ident_edge_actuator_identification_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử CA](../tests/test_ident_ca.py) bổ sung **15 tests**, tổng **244 tests BQ–CA**. Đây là software verification trên plant cùng model family, chưa phải nhận dạng hardware. Chưa có variable/fractional delay, closed-loop identification, colored noise hay confidence bounds; không tự áp dụng model/gain vào thiết bị. Nguồn: [MathWorks ARX](https://www.mathworks.com/help/ident/ref/arx.html), [Model order/delay selection](https://www.mathworks.com/help/ident/ug/preliminary-step-estimating-model-orders-and-input-delays.html).

## Chuyên đề CB — Online RLS & phát hiện actuator drift (01/12/2026)

**3 bài nền tảng + 1 capstone**, nối mô hình offline CA với theo dõi tham số thay đổi trên stream mô phỏng:

1. [Bài 274 — Recursive least squares](08_Robotics_Autonomous_Driving_and_Control/online_edge_recursive_least_squares.py): scaled ARX, forgetting factor, inverse-information prior, residual trước update và kiểm tra positive definiteness.
2. [Bài 275 — Excitation/model gate](08_Robotics_Autonomous_Driving_and_Control/online_edge_excitation_model_gate.py): cửa sổ Gram 256 mẫu, condition infinity, ngừng update khi thiếu excitation và bounds khi xuất model.
3. [Bài 276 — Residual CUSUM](08_Robotics_Autonomous_Driving_and_Control/online_edge_residual_cusum.py): tích lũy hai phía, baseline mean/scale, alarm chốt và saturation của accumulator.
4. [Bài 277 — Actuator drift capstone](08_Robotics_Autonomous_Driving_and_Control/online_edge_actuator_drift_capstone.py): gain/tau đổi từ 0.85/20 ms sang 0.65/35 ms; so baseline, RLS lambda=1 và lambda=0.995 trên 1500 mẫu sine giữ riêng.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/online_edge_actuator_drift_capstone.py
python -m unittest discover -s tests -v
```

Demo: alarm đầu tại transition **3500**, RLS có forgetting cho gain **0.649325**, tau **34.997112 ms**. Held-out free-run RMS baseline/lambda=1/lambda=0.995: **0.00089400 / 0.00036680 / 0.00000333 m/s**. [Bộ kiểm thử CB](../tests/test_online_cb.py) bổ sung **18 tests**, tổng **262 tests BQ–CB**; đối chiếu nghiệm weighted batch, rank/condition, publication bounds, CUSUM hai dấu và holdout isolation.

Đây là software verification cùng model family, delay cố định đã biết; chưa đo hardware hay adaptive closed-loop control. Condition gate chỉ chẩn đoán cửa sổ hiện tại; CUSUM chưa được hiệu chuẩn xác suất false alarm. Nguồn: [MathWorks online estimation](https://www.mathworks.com/help/ident/ug/algorithms-for-online-estimation.html), [NIST CUSUM](https://itl.nist.gov/div898/software/dataplot/refman1/auxillar/cusum.htm).

## Chuyên đề CC — Vòng PI rời rạc & kiểm tra ổn định từ mô hình nhận dạng (02/12/2026)

**3 bài nền tảng + 1 capstone**, dùng hai frozen models của CB để phân tích và chọn gain offline:

1. [Bài 278 — Discrete frequency response](08_Robotics_Autonomous_Driving_and_Control/loop_edge_discrete_frequency_response.py): chuyển ARX sang G(z), giữ đúng transport delay và một sample do convention y[k+1]; đánh giá trên unit circle.
2. [Bài 279 — Backward Euler PI](08_Robotics_Autonomous_Driving_and_Control/loop_edge_backward_euler_pi.py): tích phân error hiện tại trước output, saturation và conditional anti-windup; phân biệt linear C(z) với controller có clamp.
3. [Bài 280 — Schur stability](08_Robotics_Autonomous_Driving_and_Control/loop_edge_schur_stability.py): dựng characteristic polynomial đúng timing, Schur recursion và trạng thái boundary khi gần tolerance.
4. [Bài 281 — PI screening capstone](08_Robotics_Autonomous_Driving_and_Control/loop_edge_pi_screening_capstone.py): 54 tổ hợp gain/tau/delay từ hai model CB; loại gain không ổn định, xếp hạng bằng worst-case IAE trên step nhỏ.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/loop_edge_pi_screening_capstone.py
python -m unittest discover -s tests -v
```

Demo chọn **kp=1, ki=50/s**, stable **54/54** trường hợp, worst IAE **5.31174463e-7 m**, worst peak/reference **1.162267**. Candidate kp=10, ki=200/s chỉ stable **8/54** nên bị loại. [Bộ kiểm thử CC](../tests/test_loop_cc.py) bổ sung **19 tests**, tổng **281 tests BQ–CC**: sine demodulation, PI timing/anti-windup, known-root Schur fixtures, polynomial recurrence và grid screening.

Kết quả chỉ áp dụng finite grid của frozen linear models và step không saturation. Chưa chứng minh continuum uncertainty, switching/adaptive stability hay hardware behavior; không tự áp dụng gains vào thiết bị. Nguồn: [MathWorks frequency response](https://www.mathworks.com/help/ident/ref/dynamicsystem.freqresp.html), [Discrete PI](https://www.mathworks.com/help/control/ug/discrete-time-proportional-integral-derivative-pid-controller.html), [Schur-Cohn test](https://www.mathworks.com/help/dsp/ref/polynomialstabilitytest.html), [Rusu & Astola, Appendix A](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1425.pdf).

## Chuyên đề CD — PI fixed-point & lượng tử hóa ADC (03/12/2026)

**3 bài nền tảng + 1 capstone**, đưa PI của CC sang số học integer với giới hạn word rõ ràng:

1. [Bài 282 — Signed Q arithmetic](08_Robotics_Autonomous_Driving_and_Control/fixed_edge_signed_q_arithmetic.py): word/fraction bits, rounding ties away from zero, checked overflow, saturation và bất đối xứng full-scale signed16.
2. [Bài 283 — Wide-integral PI](08_Robotics_Autonomous_Driving_and_Control/fixed_edge_wide_integral_pi.py): signal (16,15), coefficient (16,12), integral signed32/F27 và intermediate signed64; giữ increment nhỏ hơn output LSB, conditional anti-windup trước output rounding.
3. [Bài 284 — Bipolar ADC feedback](08_Robotics_Autonomous_Driving_and_Control/fixed_edge_bipolar_adc_feedback.py): ideal ADC 12-bit, zero-code calibration, clipping diagnostics và error subtraction signed32 trước clamp signed16.
4. [Bài 285 — Quantized servo capstone](08_Robotics_Autonomous_Driving_and_Control/fixed_edge_quantized_servo_capstone.py): plant fit từ CA, PI kp=1/ki=50/s của CC, delay 7/12 ms; so float ideal, fixed ideal và fixed có ADC trên setpoint đảo chiều.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/fixed_edge_quantized_servo_capstone.py
python -m unittest discover -s tests -v
```

Demo: coefficient ki hiệu dụng **50.048828125/s**; giữ integral F27 giúp error một signal LSB tích lũy ra **5 output codes sau 100 ticks**. RMS trên true velocity ở cuối hai plateau: fixed ideal **1.52649e-7 m/s**, fixed ADC **2.22768e-6 / 1.20630e-6 m/s** tại delay 7/12 ms. Cả sáu runs không clip hoặc chạm command limit. [Bộ kiểm thử CD](../tests/test_fixed_cd.py) bổ sung **19 tests**, tổng **300 tests BQ–CD**.

Đây là mô phỏng integer có kiểm tra word boundaries, chưa phải MCU benchmark hoặc bản port bit-exact CMSIS. ADC là model round-mid-tread đã khai báo; chưa noise, jitter, INL/DNL hay hardware supervision. Nguồn: [Arm CMSIS-DSP PID — overflow/saturation](https://arm-software.github.io/CMSIS-DSP/main/group__PID.html), [Analog Devices — ADC quantization](https://wiki.analog.com/university/courses/electronics/text/chapter-20).

## Chuyên đề CE — Timer wrap, deadline & command lease (04/12/2026)

**3 bài nền tảng + 1 capstone**, thêm mô hình thời gian thực thi cho vòng PI fixed-point CD:

1. [Bài 286 — Wrapping microsecond timer](08_Robotics_Autonomous_Driving_and_Control/runtime_edge_wrapping_microsecond_timer.py): uint32 modular arithmetic, elapsed và ordering theo half-range contract.
2. [Bài 287 — Periodic release/deadline gate](08_Robotics_Autonomous_Driving_and_Control/runtime_edge_periodic_deadline_gate.py): giữ phase lịch release, skip backlog, đo response/slack và loại completion tại hoặc sau deadline.
3. [Bài 288 — Command lease](08_Robotics_Autonomous_Driving_and_Control/runtime_edge_command_lease.py): refresh bằng kết quả mới/đúng hạn, chống replay, expiry chốt và không cho publish tại exact expiry xóa timeout.
4. [Bài 289 — Deadline servo capstone](08_Robotics_Autonomous_Driving_and_Control/runtime_edge_deadline_servo_capstone.py): ADC sample ở task start, PI commit ở finish; chèn stall 10 ms và poll lease độc lập trong simulator.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/runtime_edge_deadline_servo_capstone.py
python -m unittest discover -s tests -v
```

Nominal: **300** commands được chấp nhận trong 300 ms, RMS true velocity **2.63652e-6 m/s**. Stall tại 100 ms: expiry **102.2 ms**, **1** deadline miss, **9** releases bị bỏ, **100** commands được chấp nhận; tích phân không đổi sau expiry. Stop-tail đến cuối mô phỏng **80.822966 µm**; kết quả giữ nguyên khi counter tràn. [Bộ kiểm thử CE](../tests/test_runtime_ce.py) bổ sung **20 tests**, tổng **320 tests BQ–CE**.

Thời gian thực thi là input của kịch bản, chưa là WCET benchmark. Independent lease polling chỉ là giả định simulator; command zero khác MCU reset/IWDG/STO và actuator vẫn có delay/lag. Nguồn: [RFC 1982 serial arithmetic](https://www.rfc-editor.org/rfc/rfc1982.html), [FreeRTOS periodic delay](https://www.freertos.org/Documentation/02-Kernel/04-API-references/02-Task-control/03-xTaskDelayUntil), [STM32 independent watchdog](https://www.st.com/resource/en/product_training/STM32G4-WDG_TIMERS-Independent_Watchdog_IWDG.pdf).

## Chuyên đề CF — CRC telemetry & chẩn đoán timeline servo (05/12/2026)

**3 bài nền tảng + 1 capstone**, thu log thụ động từ CE và kiểm tra ảnh hưởng của transport corruption lên kết luận chẩn đoán:

1. [Bài 290 — Binary CRC frame](08_Robotics_Autonomous_Driving_and_Control/trace_edge_binary_crc_frame.py): frame little-endian 18 bytes, sequence/timestamp/command/true velocity/flag và CRC-16 poly 0x1021, init 0xffff.
2. [Bài 291 — Bounded stream decoder](08_Robotics_Autonomous_Driving_and_Control/trace_edge_bounded_stream_decoder.py): xử lý arbitrary chunk boundaries, tìm lại magic sau corruption và giữ internal buffer tối đa 18 bytes.
3. [Bài 292 — Sequence timeline](08_Robotics_Autonomous_Driving_and_Control/trace_edge_sequence_timeline.py): sequence gaps, duplicate/old-frame rejection, kiểm tra cadence timestamp và phân biệt fault thực với fault đầu tiên quan sát được.
4. [Bài 293 — Servo telemetry capstone](08_Robotics_Autonomous_Driving_and_Control/trace_edge_servo_telemetry_capstone.py): observer trước plant step của CE, 3000 snapshots với sequence/timer wrap; chèn mất frame, lỗi bit, duplicate và garbage.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/trace_edge_servo_telemetry_capstone.py
python -m unittest discover -s tests -v
```

Clean stream: **3000** records, **54000 bytes**, quan sát expiry tại **102.2 ms**. Damaged stream: **2995** records được chấp nhận, **5** missing, **1** duplicate, **2** rejected candidates; first observed expiry **102.3 ms**, trễ **100 us** do mất frame chuyển trạng thái. Không thấy command khác zero sau observed expiry. [Bộ kiểm thử CF](../tests/test_trace_cf.py) bổ sung **19 tests**, tổng **339 tests BQ–CF**; CRC đối chiếu stdlib, bit flips, fragmentation/resync, wrap và observer không đổi kết quả CE.

Chỉ internal parser buffer có bound 18 bytes; capture/output lists vẫn dùng bộ nhớ theo số record. Log 10 kHz tương đương 180 kB/s, chưa hardware logger hoặc đo callback overhead. CRC không authentication; timeline yêu cầu một session và cadence cố định. Nguồn: [Python struct](https://docs.python.org/3.11/library/struct.html), [CRC-HQX polynomial](https://docs.python.org/3.11/library/binascii.html#binascii.crc_hqx), [RFC 1982](https://www.rfc-editor.org/rfc/rfc1982.html).

## Chuyên đề CG — Bounded logger, UART backpressure & fault window (06/12/2026)

**3 bài nền tảng + 1 capstone**, thay full-stream capture bằng pipeline logging có giới hạn bộ đệm:

1. [Bài 294 — Bounded record queue](08_Robotics_Autonomous_Driving_and_Control/log_edge_bounded_record_queue.py): FIFO 16 complete frames, nonblocking drop-new, ownership copy và counters/high-water.
2. [Bài 295 — UART bit budget](08_Robotics_Autonomous_Driving_and_Control/log_edge_uart_bit_budget.py): 8N1 cần 10 line bits/payload byte; giữ fractional bits, partial byte/frame và bỏ idle credit.
3. [Bài 296 — Fault window recorder](08_Robotics_Autonomous_Driving_and_Control/log_edge_fault_window_recorder.py): last 8 accepted pre-fault records + trigger + next 8 records rồi freeze; cửa sổ tính theo record count.
4. [Bài 297 — UART backpressure capstone](08_Robotics_Autonomous_Driving_and_Control/log_edge_uart_backpressure_capstone.py): CE producer 10 kHz, queue 16, UART 115200/2 Mbaud, CF receiver và bounded recorder; drain có deadline sau khi source dừng.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/log_edge_uart_backpressure_capstone.py
python -m unittest discover -s tests -v
```

Trong 3000 records: **115200 baud** nhận **208**, drop **2792**, queue high-water **16**; **2 Mbaud** nhận đủ **3000**, không drop, high-water **1**. First-expiry acquisition/arrival: slow **103.2/129.7 ms**, fast **102.2/102.3 ms**. Cùng 17-record window nhưng span **25/1.6 ms**. Producer drop count **2792** khác observed sequence gaps **2778** vì receiver không thấy suffix đã mất. [Bộ kiểm thử CG](../tests/test_log_cg.py) bổ sung **21 tests**, tổng **360 tests BQ–CG**.

Servo physical result giữ nguyên giữa hai baud trong simulator. Callback cost chưa đưa vào WCET; chưa UART/DMA/thread thật. Pipeline buffers có bound, nhưng source CE vẫn giữ command history theo số tick. Nguồn: [FreeRTOS queue send](https://www.freertos.org/Documentation/02-Kernel/04-API-references/06-Queues/03-xQueueSend), [Microchip UART](https://www.microchip.com/content/dam/mchp/documents/OTH/ProductDocuments/ReferenceManuals/60001107H.pdf), [Python bounded deque](https://docs.python.org/3.11/library/collections.html#collections.deque).

## Chuyên đề CH — NOR journal & khôi phục log qua mất nguồn (07/12/2026)

**3 bài nền tảng + 1 capstone**, lưu diagnostic window CG vào flash giả lập sau khi capture hoàn tất:

1. [Bài 298 — NOR flash model](08_Robotics_Autonomous_Driving_and_Control/persist_edge_nor_flash_model.py): program 1->0, sector erase, page boundaries và byte-prefix power-cut injection có latch.
2. [Bài 299 — Two-slot journal](08_Robotics_Autonomous_Driving_and_Control/persist_edge_two_slot_journal.py): copy-on-write inactive sector, generation/header/CRC32, readback rồi ghi commit marker trên page riêng; scan boot và modular generation ordering.
3. [Bài 300 — Fault-window codec](08_Robotics_Autonomous_Driving_and_Control/persist_edge_fault_window_codec.py): count + CF frames, validate inner CRC/schema/sequence/cadence; 17 records cần 308 bytes, tối đa 26 records để chừa page marker.
4. [Bài 301 — Power-cut capstone](08_Robotics_Autonomous_Driving_and_Control/persist_edge_power_cut_capstone.py): CG window lấy từ CE/CF capture, hai baseline snapshots rồi thử mọi cut budget khi ghi snapshot mới.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/persist_edge_power_cut_capstone.py
python -m unittest discover -s tests -v
```

Transaction payload **308 bytes**, tổng **836 byte actions** gồm erase/program/marker. Trên **837 cut budgets**, recover **836 bản cũ / 1 bản mới**, không bản partial/mixed; mọi payload phục hồi đều decode thành window hợp lệ. [Bộ kiểm thử CH](../tests/test_persist_ch.py) bổ sung **17 tests**, tổng **377 tests BQ–CH**, gồm dedicated marker page, CRC fallback và generation wrap/ambiguity.

Kết quả chỉ đúng trong mô hình byte-atomic prefix đã khai báo. NOR thật có thể có vùng không đáng tin sau interrupted program/erase; cần recovery theo thiết bị, brownout/ECC/status và kiểm thử hardware. Chưa latency/WCET/endurance; không ghi flash trong PI task. Nguồn: [Infineon NOR semantics](https://community.infineon.com/t5/Knowledge-Base-Articles/NOR-Flash-FAQs/ta-p/255345), [Interrupted-operation recovery](https://community.infineon.com/t5/Knowledge-Base-Articles/Recover-Flash-Devices-when-Power-Failure-or-Reset-Happens-During-a-Program-or/ta-p/248567), [ST two-page EEPROM emulation concept](https://www.st.com/resource/en/application_note/an4894-how-to-use-eeprom-emulation-on-stm32-mcus-stmicroelectronics.pdf).

## Chuyên đề CI — Hold-up energy & last-gasp journal commit (09/12/2026)

**3 bài nền tảng + 1 capstone**, nối journal CH với ngân sách năng lượng khi nguồn chính mất:

1. [Bài 302 — Capacitor energy](08_Robotics_Autonomous_Driving_and_Control/hold_edge_capacitor_energy.py): usable energy giữa hai điện áp, constant-power discharge và hiệu suất converter.
2. [Bài 303 — Power-good qualifier](08_Robotics_Autonomous_Driving_and_Control/hold_edge_power_good_qualifier.py): hysteresis, 200 us startup qualification, immediate deassert tại falling threshold và timer wrap.
3. [Bài 304 — Flash energy budget](08_Robotics_Autonomous_Driving_and_Control/hold_edge_flash_energy_budget.py): số page của CH transaction, timing/load assumptions, capacitance tolerance và energy margin trước khi cho phép ghi.
4. [Bài 305 — Last-gasp capstone](08_Robotics_Autonomous_Driving_and_Control/hold_edge_last_gasp_commit_capstone.py): timed NOR simulator tiêu thụ năng lượng trước từng byte action, chèn brownout rồi reboot/recover journal.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/hold_edge_last_gasp_commit_capstone.py
python -m unittest discover -s tests -v
```

Với payload 308 bytes, timing ví dụ erase **25 ms**, page/marker **0.4 ms**, reserve **2 ms**: budget **35.8 ms**, required **21.8778 mJ** đã gồm margin 1.1 và eta 0.9. C nominal 10/20 mF, tolerance 20% cho available **14.4/28.8 mJ**. Ungated 10 mF brownout tại **32.425 ms** và recover generation 0; gated 10 mF skip, không erase/program; gated 20 mF commit generation 1 trong **33.8 ms**, rail cuối **3.002036 V**. [Bộ kiểm thử CI](../tests/test_hold_ci.py) bổ sung **19 tests**, tổng **396 tests BQ–CI**.

Đây là ideal-capacitor và byte-prefix NOR simulation với timing được cấu hình, chưa hardware hold-up assurance/WCET. Chưa ESR/aging/dropout, voltage measurement error hay interrupted-page physics; không ghi flash trong PI task. Nguồn: [TI capacitor energy sizing](https://www.ti.com/lit/ta/ssztbp1/ssztbp1.pdf), [ADI supervisor hysteresis/glitch handling](https://www.analog.com/en/resources/analog-dialogue/articles/voltage-supervisors-address-power-supply-noise-and-glitches.html).

## Chuyên đề CJ — ESR hold-up & kiểm tra các tổ hợp tham số (10/12/2026)

**3 bài nền tảng + 1 capstone**, mở rộng mô hình tụ lý tưởng CI với tổn hao và sụt áp ESR:

1. [Bài 306 — Constant-power operating point](08_Robotics_Autonomous_Driving_and_Control/esr_edge_constant_power_operating_point.py): giải current/terminal voltage qua ESR, dùng nhánh dòng thấp và công thức tránh cancellation; reject static fold.
2. [Bài 307 — Discharge energy observer](08_Robotics_Autonomous_Driving_and_Control/esr_edge_discharge_energy_observer.py): RK4 đồng thời capacitor voltage và ESR heat; kiểm tra cap energy = load + ESR + remaining.
3. [Bài 308 — Conservative ESR budget](08_Robotics_Autonomous_Driving_and_Control/esr_edge_conservative_commit_budget.py): nâng capacitor cutoff để giữ terminal floor và chặn trên ESR loss khi lập ngân sách năng lượng.
4. [Bài 309 — Hold-up corner capstone](08_Robotics_Autonomous_Driving_and_Control/esr_edge_hold_up_corner_capstone.py): 48 tổ hợp C/V/ESR/P/eta cho mỗi ví dụ C20/40mF, dùng planned duration 35.8ms của CI và timestep 50us.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/esr_edge_hold_up_corner_capstone.py
python -m unittest discover -s tests -v
```

Ví dụ nominal **20 mF**: ideal gate chấp nhận nhưng ESR gate từ chối, chỉ **38/48** cases giữ terminal >=2.7V trong suốt duration. Ví dụ **40 mF**: ESR gate chấp nhận, **48/48** cases vượt qua, terminal thấp nhất **2.758365 V**. Max absolute energy residual hai nhóm khoảng **1.04e-15 J**. [Bộ kiểm thử CJ](../tests/test_esr_cj.py) bổ sung **18 tests**, tổng **414 tests BQ–CJ**.

Finite-grid và sufficient bound chỉ áp dụng declared constant-ESR/P model; không là khuyến nghị mua tụ hoặc chứng nhận converter/hardware. Chưa ESR spectrum/temperature, current limit, loop dynamics hay real flash timing. Nguồn: [ADI ESR/constant-power ride-through](https://www.analog.com/en/resources/technical-articles/replace-batteries-in-power-ride-through-applications-with-robust-supercaps.html), [Eaton supercapacitor application guide](https://www.eaton.com/us/en-us/products/electronic-components/topics/supercapacitor-applications-guide.html).

## Chuyên đề CK — Đo C/ESR bằng xung dòng & khoảng sai số thiết bị (11/12/2026)

**3 bài nền tảng + 1 capstone**, từ giá trị C/ESR giả định sang nhận dạng trên dữ liệu phép đo mô phỏng:

1. [Bài 310 — Capacitor pulse measurement](08_Robotics_Autonomous_Driving_and_Control/pulse_edge_capacitor_measurement.py): step ESR, constant-current droop, ADC16-bit/4.096V, bounded noise và common offset.
2. [Bài 311 — Centered C/ESR fit](08_Robotics_Autonomous_Driving_and_Control/pulse_edge_capacitance_esr_fit.py): line slope/intercept, extrapolate về t=0 để tránh gán capacitor droop thành ESR; current calibration bias vẫn còn.
3. [Bài 312 — Bounded health gate](08_Robotics_Autonomous_Driving_and_Control/pulse_edge_bounded_health_gate.py): C/ESR intervals từ endpoint voltage/current error bounds; phân biệt PASS, FAIL và UNCERTAIN.
4. [Bài 313 — Capacitor health capstone](08_Robotics_Autonomous_Driving_and_Control/pulse_edge_capacitor_health_capstone.py): bốn synthetic components và nối C_low/R_high vào conservative hold-up screen CJ.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/pulse_edge_capacitor_health_capstone.py
python -m unittest discover -s tests -v
```

Healthy C40mF/R0.5ohm cho estimate **40.173261 mF / 0.498163 ohm**, bounds C **39.696697..40.718439 mF**, R **0.491273..0.506637 ohm**. Kết quả healthy/low-C/high-ESR/boundary: **PASS/FAIL/FAIL/UNCERTAIN**; chỉ healthy được phép yêu cầu commit sau CJ energy check. Near-threshold point estimate có vẻ đạt nhưng interval vẫn cắt ngưỡng nên không auto-pass. [Bộ kiểm thử CK](../tests/test_pulse_ck.py) bổ sung **17 tests**, tổng **431 tests BQ–CK**, gồm known-line fixture và truth coverage trên 72 instrument fixtures.

Đây là offline synthetic identification với ideal linear model, exact time và deterministic instrument bounds. Chưa current-source settling/compliance dynamics, ADC gain/offset drift, dielectric absorption hoặc hardware qualification; policy C_min32mF/R_max1ohm là ví dụ. Nguồn: [TI pulse measurement concepts](https://www.ti.com/lit/an/sdaa084/sdaa084.pdf).

## Chuyên đề CL — AFE settling, bù ramp lag & calibrated ESR bounds (12/12/2026)

**3 bài nền tảng + 1 capstone**, thêm bộ lọc sensor một pole vào phép đo CK để kiểm tra sai lệch ESR:

1. [Bài 314 — Exact ramp filter](08_Robotics_Autonomous_Driving_and_Control/afe_edge_exact_ramp_filter.py): nghiệm exact cho input ramp, trạng thái frontend trước pulse và residual exponential transient.
2. [Bài 315 — Settled ramp compensation](08_Robotics_Autonomous_Driving_and_Control/afe_edge_settled_ramp_compensation.py): lấy mẫu sau 8*tau_upper và sửa intercept bằng calibrated tau; chờ settling không tự xóa steady ramp lag.
3. [Bài 316 — Calibrated health bounds](08_Robotics_Autonomous_Driving_and_Control/afe_edge_calibrated_health_bounds.py): chặn transient còn lại, đưa tau/current/voltage uncertainty vào C/ESR intervals.
4. [Bài 317 — Filtered health capstone](08_Robotics_Autonomous_Driving_and_Control/afe_edge_filtered_health_capstone.py): healthy, hidden-high-ESR, boundary và low-C; so fit thô với model-aware decision.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/afe_edge_filtered_health_capstone.py
python -m unittest discover -s tests -v
```

Tau thật 3ms, independent calibration **2.8..3.2ms**, giữ **75 samples từ 26..100ms**. Mẫu thật R=**1.04ohm** cho raw ESR **0.960964ohm** (point-only pass), corrected **1.035650ohm**, interval **1.016533..1.056831ohm**, nên **FAIL**. Bốn outcomes: **PASS/FAIL/UNCERTAIN/FAIL**. [Bộ kiểm thử CL](../tests/test_afe_cl.py) bổ sung **16 tests**, tổng **447 tests BQ–CL**, gồm exact step/ramp, subdivision identity và truth coverage trên 48 tau/current/noise fixtures.

Bounds phụ thuộc prior C>=20mF/R<=2ohm, tau calibration độc lập, initial frontend settled và one-pole linear model. Đây là software measurement study; chưa extra poles/SAR kickback/timestamp uncertainty hay hardware qualification. Nguồn: [ADI frontend/RC settling](https://www.analog.com/en/resources/analog-dialogue/articles/front-end-amp-and-rc-filter-design.html), [ADI precision-ADC filter considerations](https://www.analog.com/en/resources/analog-dialogue/articles/practical-filter-design-precision-adcs.html).

## Chuyên đề CM — Hiệu chuẩn step, tau bounds & kiểm tra mô hình (13/12/2026)

**3 bài nền tảng + 1 capstone**, đo tau bằng dữ liệu step độc lập trước khi dùng CL để đánh giá C/ESR:

1. [Bài 318 — Step response capture](08_Robotics_Autonomous_Driving_and_Control/cal_edge_step_response_capture.py): step3.3->3.0V, pre/final settled levels riêng, 15 transient samples và bounded ADC error.
2. [Bài 319 — Log-decay fit](08_Robotics_Autonomous_Driving_and_Control/cal_edge_log_decay_fit.py): centered log-linear point estimate, chỉ dùng decay samples đủ lớn so với noise floor.
3. [Bài 320 — Tau feasibility bounds](08_Robotics_Autonomous_Driving_and_Control/cal_edge_tau_feasibility_bounds.py): interval từ normalized decay ratios, giao constraints của mọi sample và reject khi không có tau chung.
4. [Bài 321 — Calibrated sensor capstone](08_Robotics_Autonomous_Driving_and_Control/cal_edge_calibrated_sensor_capstone.py): đưa interval/midpoint tau đo được vào CL; giữ calibration và capacitor pulse là hai acquisition riêng.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/cal_edge_calibrated_sensor_capstone.py
python -m unittest discover -s tests -v
```

Sensor3ms cho interval **2.992723..3.009962ms**, healthy ESR corrected **0.497814ohm**, **PASS**. Sensor4.2ms cho **4.189770..4.212838ms**, capacitorR1.04 corrected **1.035621ohm**, **FAIL**. Mixture fast3ms/slow12ms20% bị **CALIBRATION_REJECTED** trước health evaluation. Point log-fit chỉ là diagnostic; nó không được ghi đè interval/model check. [Bộ kiểm thử CM](../tests/test_cal_cm.py) bổ sung **16 tests**, tổng **463 tests BQ–CM**, gồm truth coverage trên36 tau/noise fixtures.

Nonempty tau intersection chỉ là điều kiện tương thích cần thiết, chưa chứng minh model một pole đúng; correlations được bỏ qua theo hướng nới bounds. Exact-time/error-bound/stable-session assumptions vẫn bắt buộc. Chưa physical calibration stimulus hay hardware traceability. Nguồn: [ADI single-pole settling](https://www.analog.com/en/resources/design-notes/settling-time-calculator-tutorial.html), [ADI frontend RC model](https://www.analog.com/en/resources/analog-dialogue/articles/front-end-amp-and-rc-filter-design.html).

## Chuyên đề CN — Sai số timestamp trong hiệu chuẩn tau (14/12/2026)

**3 bài nền tảng + 1 capstone**, mở rộng CM từ exact-time sang bounded clock scale, trigger-origin error và sample-tag error:

1. [Bài 322 — Timestamp windows](08_Robotics_Autonomous_Driving_and_Control/timecal_edge_timestamp_windows.py): đảo model `tag=(1+clock_error)*true_time+edge_error+sample_error` thành khoảng physical time; kiểm tra mốc step và thứ tự mẫu.
2. [Bài 323 — Joint voltage/time tau bounds](08_Robotics_Autonomous_Driving_and_Control/timecal_edge_tau_time_bounds.py): ghép time-low/q-low và time-high/q-high, giao constraints của mọi sample; zero timing budget khớp thuật toán CM.
3. [Bài 324 — Calibration precision gate](08_Robotics_Autonomous_Driving_and_Control/timecal_edge_precision_gate.py): ngưỡng bài tập 5% cho `(tau_high-tau_low)/tau_midpoint`; khoảng quá rộng là **TIMING_UNRESOLVED**, không có khoảng phù hợp là **CALIBRATION_REJECTED**.
4. [Bài 325 — Timing-aware health capstone](08_Robotics_Autonomous_Driving_and_Control/timecal_edge_timed_health_capstone.py): chỉ calibration **READY** mới thu pulse và đánh giá C/ESR qua CL.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/timecal_edge_timed_health_capstone.py
python -m unittest discover -s tests -v
```

Sensor3ms cho khoảng **2.981999..3.030057ms**, width **1.5987%**, ESR corrected **0.497931ohm/PASS**. Sensor4.2ms cho **4.180359..4.236733ms**, ESR **1.035801ohm/FAIL**. Tăng edge/sample bounds lên300us/100us cho width **8.9605%**, **TIMING_UNRESOLVED**; extra exponential vẫn **CALIBRATION_REJECTED**. [Bộ kiểm thử CN](../tests/test_timecal_cn.py) thêm **17 tests**, tổng **480 tests BQ–CN**, gồm108 fixtures tau/clock/edge/noise và kiểm tra hai trường hợp bị chặn không thu capacitor pulse.

Bounds chỉ bao phủ timing của **step calibration**. Pulse riêng vẫn có exact-time assumption của CL, chưa bao phủ shared-clock hardware end-to-end. Common clock/edge correlations được nới theo sample nên nonempty intersection không chứng minh model đúng. Hard bounds là giả định độc lập; không chuyển RMS jitter thành hard bound hoặc xem ngưỡng5% là tiêu chuẩn thiết bị. Nguồn thuật ngữ timing: [ADI MT-007](https://www.analog.com/media/en/training-seminars/tutorials/MT-007.pdf); model exponential từ [ADI settling tutorial](https://www.analog.com/en/resources/design-notes/settling-time-calculator-tutorial.html).

## Chuyên đề CO — Sai số thời gian pulse trong khoảng C/ESR (15/12/2026)

**3 bài nền tảng + 1 capstone**, tiếp nối CN bằng giới hạn thời gian vật lý cho cả phép hiệu chuẩn step và pulse đo linh kiện:

1. [Bài 326 — Tagged pulse capture](08_Robotics_Autonomous_Driving_and_Control/pulsetime_edge_tagged_capture.py): clock scale, pulse-origin error và sample-tag error tạo physical-time windows cho dữ liệu CL.
2. [Bài 327 — Settled slope bounds](08_Robotics_Autonomous_Driving_and_Control/pulsetime_edge_settled_slope.py): chỉ giữ mẫu có `time_low>=8*tau_high`; endpoint durations cho `q=I/C` bounds, cộng remaining transient vào voltage error.
3. [Bài 328 — Timed health bounds](08_Robotics_Autonomous_Driving_and_Control/pulsetime_edge_health_bounds.py): truyền khoảng thời gian/slope/tau/current vào C và ESR; zero pulse timing budget khớp CL.
4. [Bài 329 — Clock-aware health capstone](08_Robotics_Autonomous_Driving_and_Control/pulsetime_edge_clock_health_capstone.py): CN calibration gate trước pulse riêng, cả hai acquisition dùng cùng clock-scale error nhưng khác trigger error trong fixture.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/pulsetime_edge_clock_health_capstone.py
python -m unittest discover -s tests -v
```

Mẫu40mF/.5ohm cho C **39.629409..40.794721mF**, ESR **0.485469..0.512035ohm**, **PASS**. Mẫu40mF/1.04ohm cho ESR **1.017647..1.054964ohm**, **FAIL**; ESR1ohm cho **0.978844..1.015375ohm**, **UNCERTAIN**; mẫu28mF/.8ohm **FAIL** do C. Broad/incompatible calibration vẫn chặn acquisition với **TIMING_UNRESOLVED/CALIBRATION_REJECTED**. [Bộ kiểm thử CO](../tests/test_pulsetime_co.py) thêm **19 tests**, tổng **499 tests BQ–CO**, gồm288 joint calibration/pulse fixtures và kiểm tra settling theo thời gian sớm nhất.

Outer bounds cho phép clock/tau/endpoint errors tương quan, không cần giả định độc lập giữa hai acquisition. Kết quả vẫn phụ thuộc hard bounds đã khai báo, one-pole frontend ổn định, current constant trong giới hạn và prior C>=20mF/R<=2ohm. Chưa hardware timestamp characterization, drift/ESL/leakage hay directed-rounding certification. Nguồn: [ADI MT-007 timing](https://www.analog.com/media/en/training-seminars/tutorials/MT-007.pdf), [ADI frontend RC settling](https://www.analog.com/en/resources/analog-dialogue/articles/front-end-amp-and-rc-filter-design.html).

## Chuyên đề CP — Thời hạn hiệu chuẩn, drift & đo lặp (17/12/2026)

**7 bài: 3 nền tảng + 1 capstone + 3 mở rộng**, tiếp nối CO với session metadata và quy trình đo hữu hạn:

1. [Bài 330 — Calibration lifetime](08_Robotics_Autonomous_Driving_and_Control/session_edge_calibration_lifetime.py): monotonic age, thời hạn phải bao phủ toàn bộ pulse0.1s.
2. [Bài 331 — Drift envelope](08_Robotics_Autonomous_Driving_and_Control/session_edge_drift_envelope.py): mở rộng tau bằng `rate*(age+duration)`; rate5us/s là giả định bài tập.
3. [Bài 332 — Reference check](08_Robotics_Autonomous_Driving_and_Control/session_edge_reference_check.py): khoảng tham chiếu rời envelope thì reject; overlap không chứng minh model đúng và không tự thu hẹp drift budget.
4. [Bài 333 — Session health capstone](08_Robotics_Autonomous_Driving_and_Control/session_edge_health_capstone.py): age/reference gate trước pulse CO; **PASS/FAIL/UNCERTAIN/CALIBRATION_REJECTED/REFERENCE_REJECTED**.
5. [Bài 334 — Interval consensus](08_Robotics_Autonomous_Driving_and_Control/session_edge_interval_consensus.py): giao C/R bounds cho cùng linh kiện ổn định; rỗng thì reject, không majority vote.
6. [Bài 335 — Bounded repetition](08_Robotics_Autonomous_Driving_and_Control/session_edge_bounded_repetition.py): tối thiểu2/tối đa4 lần theo policy mặc định, chỉ dừng sớm khi quyết định rõ; mâu thuẫn là MEASUREMENT_REJECTED.
7. [Bài 336 — Repeated health capstone](08_Robotics_Autonomous_Driving_and_Control/session_edge_repeated_health_capstone.py): kiểm tra session từng lần với thời gian10/10.2/10.4/10.6s và noise seeds khác nhau; mẫu tốt **PASS sau2**, ESR1.04ohm **FAIL sau2**, ESR1ohm **UNCERTAIN sau4**.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/session_edge_health_capstone.py
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/session_edge_repeated_health_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử CP](../tests/test_session_cp.py) bổ sung **25 tests**, tổng **524 tests BQ–CP**: expiry boundary, full pulse horizon,45 drift-grid points,27 age/tau/ESR health fixtures, reference rejection, interval consistency, exact acquisition budgets và per-run session checks. Session60s và drift5us/s chỉ là teaching policy; không là lịch hiệu chuẩn do NIST khuyến nghị. Tau giữ hằng trong mỗi pulse; repeated intersection yêu cầu cùng C/R ổn định. Sai số hệ thống chung không giảm theo sqrt(N), overlap không chứng minh joint feasibility, chưa hardware evidence hay directed-rounding certification. Nguồn bối cảnh: [NIST calibration intervals](https://www.nist.gov/calibrations/recommended-calibration-interval), [NIST drift](https://www.itl.nist.gov/div898/handbook/mpc/section4/mpc453.htm).

## Chuyên đề CQ — Đúng sensor, cấu hình & thời gian của bằng chứng đo (18/12/2026)

**3 bài nền tảng + 1 capstone**, bổ sung metadata cho pipeline CP/CO:

1. [Bài 337 — Measurement identity](08_Robotics_Autonomous_Driving_and_Control/evidence_edge_measurement_identity.py): binding `(sensor_id, config_revision, clock_domain)`; nhãn cấu hình/clock phải thay đổi khi behavior hoặc timer epoch thay đổi.
2. [Bài 338 — Reference freshness](08_Robotics_Autonomous_Driving_and_Control/evidence_edge_reference_freshness.py): completion time và lifetime2s theo teaching policy; freshness phải bao phủ cả pulse0.1s.
3. [Bài 339 — Acquisition gate](08_Robotics_Autonomous_Driving_and_Control/evidence_edge_acquisition_gate.py): exact identity match, acquisition ordering, reference freshness và session lifetime; kiểm tra consistency tại thời điểm lấy reference rồi dùng drift envelope của thời điểm pulse.
4. [Bài 340 — Bound health capstone](08_Robotics_Autonomous_Driving_and_Control/evidence_edge_bound_health_capstone.py): healthy/high-ESR/boundary cho **PASS/FAIL/UNCERTAIN**; stale, wrong-sensor, changed-config, rebooted-clock, future-reference đều chặn acquisition.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/evidence_edge_bound_health_capstone.py
python -m unittest discover -s tests -v
```

Mẫu tốt có ESR **0.482848..0.512409ohm/PASS**; ESR1.04ohm cho **1.015027..1.055339ohm/FAIL**; ESR1ohm cho **0.976041..1.015566ohm/UNCERTAIN**. [Bộ kiểm thử CQ](../tests/test_evidence_cq.py) thêm **19 tests**, tổng **543 tests BQ–CQ**, gồm historical consistency không bị che bởi later drift, boundary freshness, full pulse horizon và5 cases không thu pulse.

Metadata là nhãn do caller cung cấp, chưa xác thực thiết bị, chống giả nhãn hoặc chứng minh metrological traceability. Thời gian monotonic phải cùng clock domain; error/drift bounds và one-pole/current assumptions vẫn có điều kiện như CP/CO. Chưa hardware evidence; lifetime2s là policy bài tập. Nguồn bối cảnh: [NIST metrological traceability](https://www.nist.gov/metrology/metrological-traceability).

## Chuyên đề CR — Kiểm tra hoàn tất trước khi công bố kết quả (19/12/2026)

**3 bài nền tảng + 1 capstone**, bổ sung completion checks sau CQ:

1. [Bài 341 — Pulse ticket](08_Robotics_Autonomous_Driving_and_Control/completion_edge_pulse_ticket.py): immutable snapshot của calibration/reference/identity; deadline là min của issue+250ms, calibration expiry và reference expiry.
2. [Bài 342 — Capture record](08_Robotics_Autonomous_Driving_and_Control/completion_edge_capture_record.py): observed identity, start/completion times và dữ liệu pulse; kiểm tra đủ100ms và last-sample timing feasibility.
3. [Bài 343 — Result gate](08_Robotics_Autonomous_Driving_and_Control/completion_edge_result_gate.py): publication trước deadline, completion identity khớp, full capture hợp lệ; reauthorize tại actual start rồi mới tính CO bounds.
4. [Bài 344 — Completion health capstone](08_Robotics_Autonomous_Driving_and_Control/completion_edge_health_capstone.py): **PASS/FAIL/UNCERTAIN** cho3 linh kiện; queued-late, changed-config, short-capture, late-analysis không công bố component bounds.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/completion_edge_health_capstone.py
python -m unittest discover -s tests -v
```

Mẫu tốt ESR **0.483135..0.512698ohm/PASS**, ESR1.04ohm cho **1.015130..1.055444ohm/FAIL**, ESR1ohm **0.975526..1.015040ohm/UNCERTAIN**. [Bộ kiểm thử CR](../tests/test_completion_cr.py) thêm **18 tests**, tổng **561 tests BQ–CR**, kiểm tra expiry-limited deadline, inclusive boundary, actual-start reauthorization và không infer C/ESR khi completion bị chặn.

Budget250ms là teaching policy, không real-time guarantee. Caller cung cấp monotonic timestamps/identity trung thực; record không phát hiện thay đổi cấu hình tạm thời rồi khôi phục. Ticket chưa single-use, không cancellation/concurrency hoặc hardware attestation. Host/pulse physical seconds phải tương thích như declared model; giữ các giả định CO về tau/current/voltage. Nguồn clock semantics: [Python monotonic clock](https://docs.python.org/3/library/time.html#time.monotonic).

## Chuyên đề CS — Vòng đời yêu cầu, hủy & chặn completion trùng (20/12/2026)

**3 bài nền tảng + 1 capstone**, single-owner state machine bao quanh CR:

1. [Bài 345 — Bounded request table](08_Robotics_Autonomous_Driving_and_Control/lifecycle_edge_bounded_requests.py): capacity1..16, owner-scoped handles tăng dần, không eviction/reuse trong batch; full table reject.
2. [Bài 346 — Request transitions](08_Robotics_Autonomous_Driving_and_Control/lifecycle_edge_request_transitions.py): PENDING/RUNNING/FINALIZING và terminal DONE/CANCELLED/FAILED; chỉ cho phép6 transitions đã khai báo.
3. [Bài 347 — Completion owner](08_Robotics_Autonomous_Driving_and_Control/lifecycle_edge_completion_owner.py): consume RUNNING request trước CR analysis; duplicate/cancelled/unknown completion không infer; exception chuyển FAILED rồi re-raise.
4. [Bài 348 — Cancellation health capstone](08_Robotics_Autonomous_Driving_and_Control/lifecycle_edge_cancel_health_capstone.py): component **PASS/FAIL/UNCERTAIN**, duplicate và cancelled completions **REQUEST_REJECTED**; deadline rejection cũng consume request, không retry bằng timestamp cũ.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/lifecycle_edge_cancel_health_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử CS](../tests/test_lifecycle_cs.py) bổ sung **18 tests**, tổng **579 tests BQ–CS**: exhaustive30 state/event pairs, capacity/foreign handles, cancellation trước/sau start, terminal failure cleanup, reentrant finish và at-most-once inference. Capstone có8 outcomes nhưng chỉ4 lần vào CR analysis; rejected requests không trả lại bounds của PASS trước đó.

Chỉ synchronous single-thread owner, không threaded race proof hoặc durable exactly-once delivery. Cancel là logical state, chưa hủy current source/phần cứng. Adapter phải gắn đúng handle với capture; labels/times vẫn do caller cung cấp. Owner/table tồn tại suốt batch, retired entries giữ capacity để tránh alias với completion trễ. Bối cảnh cancellation semantics: [Python task cancellation](https://docs.python.org/3/library/asyncio-task.html#task-cancellation); bài này dùng pure state machine, không triển khai asyncio task cancellation.

## Chuyên đề CT — Tái sử dụng slot với generation handle (21/12/2026)

**3 bài nền tảng + 1 capstone**, mở rộng CS từ append-only batch sang reusable bounded slots:

1. [Bài 349 — Generation pool](08_Robotics_Autonomous_Driving_and_Control/recycle_edge_generation_pool.py): handle `(owner, slot, generation)`, capacity1..16; tăng generation khi cấp lại, không wrap khi chạm giới hạn255 mặc định.
2. [Bài 350 — Terminal reclamation](08_Robotics_Autonomous_Driving_and_Control/recycle_edge_terminal_reclamation.py): chỉ thu hồi DONE/CANCELLED/FAILED; giữ counter, xóa ticket/state; mọi thao tác kiểm tra generation trước.
3. [Bài 351 — Generation completion](08_Robotics_Autonomous_Driving_and_Control/recycle_edge_generation_completion.py): stale/duplicate completion bị chặn trước CR analysis; FINALIZING chặn reentrant finish/retire; lỗi phân tích chuyển FAILED rồi propagate.
4. [Bài 352 — Recycled health capstone](08_Robotics_Autonomous_Driving_and_Control/recycle_edge_health_capstone.py): một slot cho generations1/2/3, normal outcomes **PASS/FAIL/UNCERTAIN**, old/duplicate completions **REQUEST_REJECTED**; limit3 cố ý gây exhaustion sau lần thứ3.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/recycle_edge_health_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử CT](../tests/test_recycle_ct.py) thêm **18 tests**, tổng **597 tests BQ–CT**: stale/foreign/malformed handles, saturation, generation exhaustion, terminal-only retirement,100 reuses với storage cố định và reentrant callbacks. Capstone có8 outcomes nhưng chỉ3 lần gọi CR analysis.

Generation exhaustion có chủ ý giảm availability để tránh stale alias; không tự reset counter. Single-thread/process-local owner, chưa persistence, threaded race proof hay physical cancellation. Adapter chịu trách nhiệm gắn handle đúng capture; labels/timestamps và CO model assumptions vẫn do caller bảo đảm. Fixture cùng thời gian chỉ tách biệt bài học về slot lifecycle; vận hành thật cần ticket/time mới. Nguồn object identity: [Python data model](https://docs.python.org/3/reference/datamodel.html#objects-values-and-types).

## Chuyên đề CU — Hàng đợi hữu hạn & kiểm tra trước khi đo (22/12/2026)

**3 bài nền tảng + 1 capstone**, ghép CT reusable owner với pending FIFO và admission tại dequeue time:

1. [Bài 353 — Rejecting FIFO](08_Robotics_Autonomous_Driving_and_Control/dispatch_edge_rejecting_fifo.py): capacity1..16, full reject giữ nguyên thứ tự, không silent eviction như append vào deque có maxlen.
2. [Bài 354 — Start admission](08_Robotics_Autonomous_Driving_and_Control/dispatch_edge_start_admission.py): exact generation/PENDING, `issue<=now` và `now+100ms<=deadline`; CQ reauthorization trước start, decision không mutate owner.
3. [Bài 355 — Bounded dispatcher](08_Robotics_Autonomous_Driving_and_Control/dispatch_edge_bounded_dispatcher.py): queue space check trước slot allocation; mỗi dequeue xử lý tối đa1 entry; expired pending request cancel/retire, accepted request RUNNING; completion luôn thu hồi terminal slot.
4. [Bài 356 — Dispatch health capstone](08_Robotics_Autonomous_Driving_and_Control/dispatch_edge_health_capstone.py): **PASS/FAIL/UNCERTAIN**, queued-expiry **START_DEADLINE_REJECTED**, cancelled entry **QUEUE_ENTRY_REJECTED**, duplicate finish **REQUEST_REJECTED**.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/dispatch_edge_health_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử CU](../tests/test_dispatch_cu.py) thêm **18 tests**, tổng **615 tests BQ–CU**: FIFO saturation, latest-start boundary, queue/slot resource conservation, stale queued generations, failed-analysis reclamation và50 expired-start cycles không leak slot.6 capstone outcomes chỉ3 lần tạo pulse và3 CR analysis calls.

Single synchronous caller, chưa hardware scheduler/cancellation hay threaded race proof. Queue capacity độc lập với owner capacity; cancelled entry giữ chỗ trong FIFO tới khi dequeue, nên caller có thể phải poll lại sau một stale entry. Slot generation vẫn có giới hạn CT. Metadata/timestamps và measurement model assumptions vẫn có điều kiện như CO–CT. Nguồn deque semantics: [Python collections.deque](https://docs.python.org/3/library/collections.html#collections.deque).

## Chuyên đề CV — Timeline không lùi & ngân sách xử lý hàng đợi (23/12/2026)

**3 bài nền tảng + 1 capstone**, thêm event ordering và bounded drain trên CU:

1. [Bài 357 — Monotonic timeline](08_Robotics_Autonomous_Driving_and_Control/event_edge_monotonic_timeline.py): chấp nhận timestamp bằng hoặc tăng; reject thời gian lùi/nonfinite trước khi ghi đè last time.
2. [Bài 358 — Budgeted drain](08_Robotics_Autonomous_Driving_and_Control/event_edge_budgeted_drain.py): tối đa budget1..16 entries/lượt; dừng READY, EMPTY hoặc BUDGET_EXHAUSTED, báo consumed/rejected counts, không đảo FIFO.
3. [Bài 359 — Guarded dispatcher](08_Robotics_Autonomous_Driving_and_Control/event_edge_guarded_dispatcher.py): guard time trước submit/cancel/drain/complete; action hợp lệ về time nhưng thất bại capacity vẫn advance timeline, không rollback thời gian.
4. [Bài 360 — Chronological health capstone](08_Robotics_Autonomous_Driving_and_Control/event_edge_timeline_health_capstone.py): bỏ qua2 cancelled entries theo budgets1/2, fresh tickets và chronological pulses cho **PASS/FAIL/UNCERTAIN**, chặn rollback event cuối.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/event_edge_timeline_health_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử CV](../tests/test_event_cv.py) thêm **17 tests**, tổng **632 tests BQ–CV**: equal/backwards clocks, rejection không mutate wrapped state, exact drain budgets, FIFO continuation, expired work reclamation và tăng capture timestamps giữa runs. Capstone drain counts **1/2/1/1**, đúng3 pulse acquisitions và rollback bị reject.

Count budget giới hạn số entry, chưa là wall-clock latency guarantee. Mỗi drain dùng một supplied timestamp; adapter thật cần resample time hoặc tính processing delay trước hardware start. Single synchronous owner, caller cung cấp monotonic timestamps cùng domain; không chứng minh clock accuracy/attestation và vẫn giữ CO–CU model assumptions. Nguồn: [Python monotonic clock](https://docs.python.org/3/library/time.html#time.monotonic).

## Chuyên đề CW — Đọc lại clock trước khi bắt đầu thu pulse (24/12/2026)

**3 bài nền tảng + 1 capstone**, mở rộng CV với clock reader và final start confirmation:

1. [Bài 361 — Sampled clock](08_Robotics_Autonomous_Driving_and_Control/resample_edge_clock_reader.py): injected callable, mỗi sample đọc1 lần và kiểm tra nondecreasing time bằng CV timeline; lỗi reader propagate.
2. [Bài 362 — Start confirmation](08_Robotics_Autonomous_Driving_and_Control/resample_edge_start_confirmation.py): read-only check exact RUNNING generation tại timestamp mới, full100ms horizon và CQ authorization. CU thêm `running_ticket` read-only adapter view.
3. [Bài 363 — Resampled drain](08_Robotics_Autonomous_Driving_and_Control/resample_edge_sampled_drain.py): clock mới cho từng dequeue, clock mới lần nữa cho READY; confirmation thất bại cancel/retire, lỗi clock sau logical start cleanup rồi propagate. Tối đa2*budget reads.
4. [Bài 364 — Resampled health capstone](08_Robotics_Autonomous_Driving_and_Control/resample_edge_health_capstone.py): dequeue10.52s còn hạn nhưng confirmation10.7s bị **CONFIRM_DEADLINE_REJECTED**;3 request mới xác nhận tại **10.83/11.03/11.23s** cho **PASS/FAIL/UNCERTAIN**.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/resample_edge_health_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử CW](../tests/test_resample_cw.py) thêm **18 tests**, tổng **650 tests BQ–CW**: boundary confirmation, time expiry trong processing, lỗi/rollback clock trước/sau dequeue, no resource leak, budget/read counts và acquisition timestamps khớp confirmed times. Confirmation bị chặn không tạo pulse; capstone chỉ3 acquisitions.

Reader phải cùng time domain với ticket và không mutate dispatcher. Mẫu chỉ là adapter mô phỏng; vẫn còn command latency sau confirmation cần bound hoặc kiểm tra tiếp ở actual hardware start. CR completion checks vẫn bắt buộc. Count budget không giới hạn latency của arbitrary reader; chưa physical IO/threaded synchronization hoặc hardware attestation. Nguồn: [Python monotonic clock](https://docs.python.org/3/library/time.html#time.monotonic).

## Chuyên đề CX — Dự phòng độ trễ lệnh & kiểm tra actual start (25/12/2026)

**3 bài nền tảng + 1 capstone**, tiếp nối CW với ngân sách command/publication delay có điều kiện:

1. [Bài 365 — Latency budget](08_Robotics_Autonomous_Driving_and_Control/launch_edge_latency_budget.py): command20ms + pulse100ms + processing10ms = reserved130ms; delay bounds là policy/evidence input, không suy từ sleep.
2. [Bài 366 — Reserved confirmation](08_Robotics_Autonomous_Driving_and_Control/launch_edge_reserved_confirmation.py): CW check rồi require full reserved horizon<=deadline, CQ recheck tại latest possible start; immutable permit gắn exact generation và delay budget.
3. [Bài 367 — Actual-start gate](08_Robotics_Autonomous_Driving_and_Control/launch_edge_actual_start_gate.py): actual start nằm trong permit interval; publication sau completion và trong cả global reservation lẫn actual-start+100ms+processing bound. Reject timing cancel/retire trước inference.
4. [Bài 368 — Launch health capstone](08_Robotics_Autonomous_Driving_and_Control/launch_edge_health_capstone.py): **PASS/FAIL/UNCERTAIN**, late-command/late-publication **LAUNCH_BUDGET_REJECTED**, thiếu headroom **LAUNCH_HEADROOM_REJECTED** không tạo pulse.

```bash
python EE_Mentorship/08_Robotics_Autonomous_Driving_and_Control/launch_edge_health_capstone.py
python -m unittest discover -s tests -v
```

[Bộ kiểm thử CX](../tests/test_launch_cx.py) thêm **18 tests**, tổng **668 tests BQ–CX**: exact budget boundaries, CQ latest-start check, observed command/processing delay, generation-stale permits, slot reclamation và CR identity check.6 capstone outcomes gồm5 synthetic acquisitions nhưng chỉ3 lần infer C/ESR; post-acquisition timing failures không hoàn tác stimulus.

Delay bounds phải được thiết lập độc lập cho adapter thật; OS scheduling/sleep không tạo hard bound. Timestamps/permits là trusted local metadata, chưa hardware attestation hoặc real-time certification. Synthetic per-case same-time fixtures chỉ cô lập budget logic; model tau/current/voltage và CR completion checks vẫn bắt buộc. Nguồn scheduler caveat: [Python sleep semantics](https://docs.python.org/3/library/time.html#time.sleep).
