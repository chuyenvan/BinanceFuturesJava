#!/bin/bash
# cho fetch xong -> 3 tien trinh se_sim (E0/E1/E2) -> parity
W=/home/ubuntu/claude_master/w3/sw_entry_p0
D=/home/ubuntu/claude_master/vz_e1_wt/research/sw_entry_p0
cd $W
while ! grep -q "FETCH XONG" fetch.log; do
  if ! pgrep -f "se_ohlc.py fetch" > /dev/null; then echo "fetch chet" >> run_sim.log; exit 1; fi
  sleep 20
done
echo "fetch xong $(date)" >> run_sim.log
python3 $D/se_sim.py --e E0 > sim_E0.log 2>&1 &
P0=$!
python3 $D/se_sim.py --e E1 > sim_E1.log 2>&1 &
P1=$!
python3 $D/se_sim.py --e E2 > sim_E2.log 2>&1 &
P2=$!
wait $P0; R0=$?
wait $P1; R1=$?
wait $P2; R2=$?
echo "sim rc $R0 $R1 $R2 $(date)" >> run_sim.log
python3 $D/se_parity.py > parity.log 2>&1
echo "parity rc $? $(date)" >> run_sim.log
