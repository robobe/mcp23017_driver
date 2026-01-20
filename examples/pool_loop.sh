#/bin/bash
i2cset -y 21 0x27 0x00 0x02
i2cset -y 21 0x27 0x0C 0x02

last=""

while true; do
  v=$(i2cget -y 21 0x27 0x12)
  # convert hex string (0x..) to number
  n=$((v))

  if [ $((n & 0x02)) -eq 0 ]; then
    s="pressed"
  else
    s="released"
  fi

  if [ "$s" != "$last" ]; then
    echo "$s ($v)"
    last="$s"
  fi

  sleep 0.05
done
