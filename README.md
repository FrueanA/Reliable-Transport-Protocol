# Reliable Transport Protocol

## Files

* 4700send - sender program
* 4700recv - receiver program
* commhelper.py - shared packet encoding/decoding + checksum helpers

## High-Level Approach

This project implements a reliable transport protocol using UDP. The sender reads all input from STDIN, splits it into chunks that fit in a datagram, and sends them to the receiver using sequenced packets. The receiver accepts packets, checks that they are valid, drops corrupted/invalid packets and buffers out of order packets, and writes data to STDOUT once it can be delivered in order.

I used a sliding window design instead of stop and wait so that multiple packets can be in transmission at one time. The sender keeps track of which packets have been sent, which ones have been acked, and which ones need to be retransmitted. The receiver sends cumulative ACKs along with a SACK bitmap so the sender can tell which packets beyond the current ACK point have already arrived.

Each packet includes a header with fields for packet type, sequence number, ACK number, SACK bitmap, advertised window, payload length, and checksum. I used CRC32 to detect corrupted packets. If a packet fails validation, it is ignored and treated as a loss.

To handle different network conditions, the sender also estimates RTT and updates its retransmit timeout over time. I also used a basic congestion control approach where the sender increases its congestion window when ACKs are arriving normally and decreases when packet loss is detected through timeout or duplicate ACKs.

## Packet Format

My protocol uses three packet types:

* DATA for file data
* ACK for acknowledgements
* FIN for finishing the transfer

The packet header contains:

* magic number
* protocol version
* packet type
* flags
* header length
* sequence number
* acknowledgement number
* SACK bitmap
* advertised window
* payload length
* checksum

The sender marks the last data packet with an EOF flag and after all data is ACKed the transfer is complete. For the empty file case, the sender sends a FIN packet directly.

## 

