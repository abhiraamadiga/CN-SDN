# SDN-Based Network Delay Measurement Tool

## Problem Statement

This project demonstrates how Software Defined Networking (SDN) can be used to measure and analyze network delay (latency) between hosts using a centralized controller.

---

## Objective

* Implement SDN using Mininet and POX
* Measure delay using ping (RTT)
* Analyze latency variations
* Observe flow rule installation

---

## Tools Used

* Mininet
* POX Controller
* Open vSwitch
* Python

---

## Network Topology

![Topology](screenshots/topology.png)

**Explanation:**

* 3 hosts (h1, h2, h3) connected to 1 switch (s1)
* Switch controlled by POX controller

---

## Proof of Execution

---

### 1. Controller Running

![Controller](screenshots/controller.png)

**Explanation:**

* Shows POX controller running
* “Switch connected” confirms controller–switch interaction
* Logs indicate packet handling

---

### 2. Connectivity Test

![PingAll](screenshots/pingall.png)

**Explanation:**

* `pingall` verifies all hosts can communicate
* 0% packet loss confirms working network

---

### 3. Delay Measurement (h1 → h2)

![Ping h1-h2](screenshots/ping_h1_h2.png)

**Explanation:**

* Shows RTT values (~0.08–0.11 ms)
* Represents network delay

---

### 4. Delay Comparison (h1 → h3)

![Ping h1-h3](screenshots/ping_h1_h3.png)

**Explanation:**

* Used to compare delay across hosts
* Helps analyze latency variation

---

### 5. Flow Table (SDN Logic)

![Flow Table](screenshots/flow_table.png)

**Explanation:**

* Displays flow rules installed by controller
* Example:

  ```
  dl_dst → output port
  ```
* Demonstrates match-action behavior

---

## Controller Logic (delay_controller.py)

The controller performs:

* **PacketIn Handling**
  Processes packets received from switch

* **MAC Learning**
  Stores MAC-to-port mapping

* **ARP Handling**
  Floods ARP packets to enable communication

* **Flow Rule Installation**
  Installs rules in switch:

  ```
  Match: destination MAC
  Action: output port
  ```

* **Forwarding Logic**

  * Unknown destination → Flood
  * Known destination → Direct forwarding

---

## Results

* Successful communication between all hosts
* RTT values show network latency
* Flow table confirms SDN control
* Delay varies slightly across hosts

---

## Conclusion

This project demonstrates SDN-based control of network traffic and effective delay measurement using Mininet and POX controller.

---

## References

* https://mininet.org
* https://github.com/noxrepo/pox

---

