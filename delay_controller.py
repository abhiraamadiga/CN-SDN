from pox.core import core
import pox.openflow.libopenflow_01 as of
from pox.lib.util import dpid_to_str

log = core.getLogger()


class DelayController(object):
    def __init__(self, connection):
        self.connection = connection
        self.mac_to_port = {}
        connection.addListeners(self)
        log.info("DelayController initialized for switch %s", dpid_to_str(connection.dpid))

    def _handle_PacketIn(self, event):
        packet = event.parsed
        if not packet.parsed:
            log.warning("Ignoring incomplete packet")
            return

        src = packet.src
        dst = packet.dst
        in_port = event.port

        # Learn MAC → port mapping
        self.mac_to_port[src] = in_port
        log.debug("Learned: %s is on port %s", src, in_port)

        # Always flood multicast / broadcast (e.g., ARP requests)
        if dst.is_multicast:
            self._flood(event)
            return

        log.info("Traffic: %s (port %s) -> %s", src, in_port, dst)

        # If destination port is known, install a flow rule
        if dst in self.mac_to_port:
            out_port = self.mac_to_port[dst]

            # Use a simple L2 match (src+dst MAC only) so ARP & IP both hit the rule
            match = of.ofp_match()
            match.dl_src = src
            match.dl_dst = dst

            # Install flow rule on switch
            flow_msg = of.ofp_flow_mod()
            flow_msg.match = match
            flow_msg.idle_timeout = 30
            flow_msg.hard_timeout = 60
            flow_msg.priority = 10
            flow_msg.actions.append(of.ofp_action_output(port=out_port))
            self.connection.send(flow_msg)
            log.debug("Flow installed: %s -> %s via port %s", src, dst, out_port)

            # Also forward the current (buffered) packet immediately
            msg = of.ofp_packet_out()
            msg.data = event.ofp
            msg.in_port = in_port
            msg.actions.append(of.ofp_action_output(port=out_port))
            self.connection.send(msg)

        else:
            # Destination unknown — flood so the host can reply and we learn its port
            log.debug("Unknown destination %s — flooding", dst)
            self._flood(event)

    def _flood(self, event):
        """Send packet out all ports except the one it arrived on."""
        msg = of.ofp_packet_out()
        msg.data = event.ofp
        msg.in_port = event.port
        msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
        self.connection.send(msg)

    def _handle_ConnectionDown(self, event):
        log.info("Switch %s disconnected", dpid_to_str(self.connection.dpid))
        self.mac_to_port.clear()


def launch():
    def start_switch(event):
        log.info("Switch connected: %s", dpid_to_str(event.dpid))
        DelayController(event.connection)

    core.openflow.addListenerByName("ConnectionUp", start_switch)
