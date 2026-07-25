from django.db import migrations

ORG_OVERVIEW = """
<p>The Media Department of Layers of Truth Church (LOT) functions as the central hub for the digital and technical broadcasting of the organization. The technical infrastructure, creative outputs, and broadcasting capabilities exist exclusively to ensure that the teachings of the Head Steward, Pastor Doyin Akerele, and the broader pastoral team reach both the physical congregation and the global online audience with absolute clarity.</p>
<p>This SOP constitutes the exhaustive operational manual for the Media Department. It is designed to ensure that any incoming volunteer or staff member can seamlessly integrate into the departmental workflow, comprehend the full scope of their responsibilities, and execute their duties with professional excellence. The department is categorized into four specialized, highly interdependent units: the Audio Unit, the Video Unit, the Graphics Unit, and the Projection Unit.</p>

<h2>Chain of Command</h2>
<p>All unit heads report directly to the Media Director, who maintains cross-functional oversight and submits directly to the Head Steward, Pastor Doyin Akerele. This structure prevents operational bottlenecks and allows for rapid decision-making during live service anomalies.</p>
<table>
<tr><th>Leadership Role</th><th>Assigned Personnel</th><th>Primary Responsibilities</th></tr>
<tr><td>Head Steward</td><td>Pastor Doyin Akerele</td><td>Exercises ultimate oversight and final executive authority over all church operations and media direction.</td></tr>
<tr><td>Assistant Head Steward</td><td>Pastor Olamide Opeyemi</td><td>Assists the Head Steward in executive oversight and operational direction.</td></tr>
<tr><td>Admin Pastor</td><td>Pastor Barnabas Ifemene</td><td>Manages administrative operations and facilities for the church and its departments.</td></tr>
<tr><td>Resident Pastor</td><td>Pastor Faith Yaya</td><td>Provides local leadership and coordinates with media for the execution of weekly congregational services.</td></tr>
<tr><td>Assistant Resident Pastor</td><td>Pastor Jasper Nshen</td><td>Assists the Resident Pastor in local leadership and service coordination.</td></tr>
<tr><td>Media Director</td><td>Pastor Jesusemilore Agbaje</td><td>Holds overarching strategic authority for the entire media department, managing unit heads, budgets, and long-term technological acquisitions.</td></tr>
<tr><td>Audio Unit Head</td><td>Bro Abraham Salifu</td><td>Chief systems engineer for all audio routing, FOH mixing, Dante networking, and broadcast audio mastering.</td></tr>
<tr><td>Video Unit Head</td><td>Bro Anthony Mordi</td><td>Oversees the live visual broadcast, camera operation, video signal flow, and stream health management.</td></tr>
<tr><td>Graphics Unit Head</td><td>Bro Joshah Taiwo</td><td>Directs all visual design initiatives, service thumbnails, brand compliance, and rapid digital asset creation.</td></tr>
<tr><td>Projection Unit Head</td><td>Sis Immanulla Saliu</td><td>Manages multi-screen LED mapping, presentation software, and flawless live projection of lyrics and scriptures via NDI.</td></tr>
<tr><td>Quality Assurance</td><td>Pastor Esther Yaya</td><td>Ensures all departmental outputs meet the required technical and visual standards before publication or live broadcast.</td></tr>
</table>
<p>No unit operates in isolation: the Projection Unit relies on the Video Unit for live IMAG feeds while sending NDI lyrics back; the Video Unit relies on the Audio Unit for the master broadcast mix; the Graphics Unit supplies visual backgrounds, thumbnails, and lower-thirds; and Quality Assurance relies on the recorded, high-fidelity outputs of both Audio and Video. Complete synchronized operation is the non-negotiable standard.</p>

<h2>Recruitment, Vetting & the Personnel Integration Pipeline</h2>
<p>Prior technical experience is not required to join the media team. The only requirements are completing the Discipleship and Assimilation class and having a willingness to serve.</p>
<h3>The Mandatory Four-Week Boot Camp and Shadowing Phase</h3>
<p>All accepted candidates, regardless of prior external professional experience, must undergo a highly structured four-week media boot camp to normalize their skills to the equipment and workflows used at the Kaduna facilities.</p>
<ul>
<li><strong>Week 1 — Facility Stewardship:</strong> focuses on behavioural patterns required for handling sensitive equipment, plus rigorous power management training — power ratings, dangers of overburdening extension cables, and operational procedures for UPS units, inverters, and backup generators.</li>
<li><strong>Week 2 — Unit-Specific Observation:</strong> the trainee shadows the unit head during live services, strictly documenting observations without touching live equipment.</li>
<li><strong>Week 3 — Supervised Operation:</strong> supervised operation during non-critical windows (rehearsals).</li>
<li><strong>Week 4 — Supervised Live Execution:</strong> the trainee is assigned a minor, low-risk live role during a Sunday service. Upon successful completion, the volunteer is officially rostered.</li>
</ul>

<h2>Final Executive Directives</h2>
<p>The media department of Layers of Truth Church operates with technical exactitude. The complex array of hardware, from Dante networks and ATEM switchers to Canon R5C cameras, are tools utilized to fulfil the organizational objectives of the church. Every member, technician, and unit head must memorize, internalize, and execute this Standard Operating Procedure without deviation.</p>
"""

AUDIO_UNIT = """
<p>Under the technical leadership of Brother Abraham Salifu, the Audio Unit bears the responsibility of capturing, mixing, and distributing the full spectrum of sound generated during every gathering. The mandate is to provide absolute, pristine clarity of the spoken word during teachings and to facilitate an immersive capture of musical segments.</p>
<p>A core principle of this SOP is that audio engineering during a live service is not a mechanical task; it demands constant intuitive alertness, confident decision-making, and the readiness to act beyond standard procedure when the situation demands it. Every member on duty is expected to think, not just follow steps.</p>
<p><strong>Scope:</strong> Sunday, Tuesday, and Thursday services. <strong>Target Audience:</strong> Audio Unit Personnel.</p>

<h2>Signal Chain Overview</h2>
<p>Every member on duty must understand the complete signal path. Ignorance of the chain is not an acceptable reason for failure during service. Members must be able to trace any fault back through this chain quickly and systematically — do not guess, trace.</p>
<ul>
<li>SOURCE (Mics, instruments, playback) &rarr; DL32 Stagebox (stage) &rarr; AES50/Ethernet &rarr; Behringer Wing FOH Console</li>
<li>Wing FOH Console &rarr; Dante Card (network) &rarr; Streaming/Recording PC (REAPER multitrack)</li>
<li>REAPER mix output &rarr; Dante out &rarr; Wing FOH Console &rarr; XLR out &rarr; Volt Audio Interface &rarr; vMix (PC)</li>
<li>vMix &rarr; YouTube / Facebook / Church Website (simultaneous or selective streaming)</li>
<li>Wing FOH Console &rarr; IEM transmitters + Wedge monitors (stage monitoring)</li>
</ul>

<h2>Reporting &amp; Setup Times</h2>
<table>
<tr><th>Service Type</th><th>Report Time</th><th>Setup Window</th></tr>
<tr><td>Sunday Service</td><td>1 hour before service start</td><td>Full 60-minute setup and soundcheck</td></tr>
<tr><td>Weekday Service</td><td>30 minutes before service start</td><td>30-minute setup and soundcheck</td></tr>
<tr><td>External / Outside Auditorium Programme</td><td>As directed, with mandatory inventory check before departure</td><td>Variable &mdash; inventory must be completed and signed off before load-out</td></tr>
</table>
<p><strong>Lateness Policy:</strong> Arriving after the designated report time without prior notification to Pastor Kabby or Brother Abraham Salifu is a conduct issue. If a member knows they will be late, they must communicate this to the unit head or a fellow duty member as early as possible.</p>

<h2>Pre-Service Procedure</h2>
<h3>Prayer</h3>
<p>Before any technical work begins, the on-duty audio team must pray together. This is not optional &mdash; the service begins spiritually before it begins technically.</p>
<h3>Pre-Service Setup Checklist</h3>
<h4>Hardware &amp; Signal Path</h4>
<ul>
<li>Power on all equipment in correct sequence: stagebox &rarr; console &rarr; amplifiers &rarr; monitors &rarr; streaming PC</li>
<li>Confirm DL32 stagebox is online and recognised by the Behringer Wing console</li>
<li>Confirm AES50/Ethernet connection between DL32 and Wing is stable (no link errors)</li>
<li>Confirm Dante card is active and routing is correct between Wing and streaming PC</li>
<li>Confirm all stage inputs are patched correctly per the standard input list (or updated list for the day)</li>
<li>Check all mic stands, cables, and connectors are secure and undamaged</li>
</ul>
<h4>Monitoring</h4>
<ul>
<li>Confirm IEM transmitters are powered and assigned to correct receivers for each musician/minister</li>
<li>Confirm wedge monitors are powered and receiving correct mix sends</li>
<li>Conduct monitor soundcheck with worship team &mdash; confirm every member can hear themselves clearly</li>
<li>Confirm no feedback, phasing, or crosstalk in monitor feeds</li>
</ul>
<h4>FOH &amp; Multitrack</h4>
<ul>
<li>Set gain structure for all active channels &mdash; avoid clipping at any stage in the chain</li>
<li>Confirm REAPER session is open, armed, and all tracks are routing correctly via Dante</li>
<li>Confirm multitrack recording is armed and monitoring is active</li>
<li>Run a brief FOH soundcheck &mdash; confirm mains are balanced and room response is acceptable</li>
</ul>
<h4>Livestream &mdash; vMix &amp; Streaming</h4>
<ul>
<li>Confirm streaming PC is on and vMix is open</li>
<li>Confirm XLR audio feed from Wing into Volt audio interface is receiving signal (check input meters in vMix)</li>
<li>Confirm vMix audio levels are appropriate &mdash; not clipping, not too low</li>
<li>Test stream to YouTube (private/unlisted test stream if possible) and confirm audio and video are synced</li>
<li>Confirm Facebook and/or church website stream destinations are configured if required for the day</li>
<li>Confirm stream key(s) are active and correct for all platforms</li>
<li>Confirm internet connection is stable &mdash; notify Pastor Kabby immediately if bandwidth is a concern</li>
</ul>
<h3>External / Outside Auditorium Programmes</h3>
<ul>
<li>A full equipment inventory must be taken before load-out &mdash; every item must be listed and verified</li>
<li>The inventory list must be signed off by the on-duty member and submitted to Pastor Kabby or a designated leader before departure</li>
<li>Upon return, a post-event inventory must confirm all items are returned in the same condition</li>
<li>Any missing or damaged item must be reported immediately to Pastor Kabby and logged in the unit WhatsApp/Telegram group</li>
</ul>

<h2>In-Service Operation</h2>
<h3>Station Responsibilities</h3>
<table>
<tr><th>Station / Role</th><th>Responsibilities During Service</th></tr>
<tr><td>FOH Mix</td><td>Manage the main house mix in real time. Balance all sources &mdash; vocals, instruments, speech. Ride faders through transitions. Make dynamic EQ and compression decisions as the service evolves.</td></tr>
<tr><td>Monitor Mix</td><td>Continuously monitor IEM and wedge feeds. Respond immediately to any hand signal or communication from musicians/ministers requesting mix adjustments. Do not wait to be asked twice.</td></tr>
<tr><td>Multitrack Recording &amp; Monitoring</td><td>Confirm REAPER is actively recording from the moment the service begins. Monitor all tracks for clipping, signal loss, or routing errors. Do not stop recording until the service is fully concluded.</td></tr>
<tr><td>Livestream Monitoring</td><td>Monitor the vMix output and stream health at all times. Confirm all streams are active, stable, and balanced. Watch latency and health indicators continuously &mdash; never assume the stream is fine.</td></tr>
</table>

<h3>The Intuitive Operator Standard</h3>
<p><strong>This is the most important section of this SOP.</strong></p>
<p><strong>Core Principle: Think, Then Act.</strong> Every Audio Unit member on duty is expected to follow this SOP and all standard procedures first. However, if every standard option has been exhausted and the problem is still unresolved &mdash; especially during a live service where stopping is not an option &mdash; the member is authorised and expected to make an intuitive, informed, independent decision to resolve the situation. Hesitation in a live service costs the congregation and the broadcast. Own your station.</p>
<p>Qualities every on-duty member must demonstrate:</p>
<ul>
<li><strong>Constant awareness</strong> &mdash; know at all times what is happening at every station, not just your own</li>
<li><strong>Anticipation</strong> &mdash; read the service; know when worship is about to transition, when a mic will be needed, when playback must be queued</li>
<li><strong>Calm under pressure</strong> &mdash; technical faults happen; the congregation must never sense a problem; resolve it quietly and quickly</li>
<li><strong>Willingness to go off-script</strong> &mdash; if the book has been followed and the problem persists, trust your training and your ears</li>
<li><strong>Long-service endurance</strong> &mdash; remain alert, focused, and at your station for the full duration without compromise</li>
</ul>

<h3>Communication Protocol During Service</h3>
<ul>
<li>All communication between duty members must be discreet &mdash; hand signals, earpiece talkback, or quiet verbal cues only</li>
<li>Do not walk away from your station without notifying another duty member to cover</li>
<li>If a problem requires physical intervention on stage, communicate with Pastor Kabby first before approaching the stage during an active session</li>
<li>Do not argue or debate technical decisions in the open during service &mdash; decide and act, discuss after</li>
</ul>

<h2>Fault Response: Real-Time Decision Framework</h2>
<blockquote><strong>Real example &mdash; intuitive decision in action:</strong> The livestream operator notices the Nord keyboard is arriving at the Wing as a mono signal on the left channel only, though console routing shows both L and R assigned. The church cannot go online with a mono keyboard. Standard check: confirm DI box connections at stage, check cable, check DL32 patch. If unresolved: duplicate the L channel in the Wing's input routing to feed both L and R outputs from the same source &mdash; creating a mono-summed stereo image for the stream. This is an off-the-book decision. It keeps the broadcast alive. It is the correct call.</blockquote>
<table>
<tr><th>Fault Scenario</th><th>Likely Cause</th><th>First Response</th><th>Escalation</th><th>If All Fails</th></tr>
<tr><td>Mic channel &mdash; no signal</td><td>Loose cable, phantom power off, DL32 patch error, muted channel</td><td>Check channel mute/fader. Confirm DL32 patch. Check the cable at the source. Toggle phantom power for the condenser.</td><td>Swap to backup mic or alternate channel</td><td>Notify pastor quietly; use nearest available open channel</td></tr>
<tr><td>Instrument &mdash; signal on one side only (e.g. Nord L only)</td><td>Faulty cable (one conductor), wrong DI patching, source output issue</td><td>Check DI/cable connections at the stage. Confirm both channels are patched in DL32 and Wing.</td><td>Duplicate L channel in Wing to feed both L and R (mono sum to stereo) &mdash; keeps stream running</td><td>Accept mono instrument in mix; notify unit head after service</td></tr>
<tr><td>Stream drops / disconnects</td><td>Internet instability, vMix crash, stream key expired, encoder overload</td><td>Check the internet. Restart stream in vMix. Confirm the stream key is valid on the platform.</td><td>Switch to a backup stream destination (e.g. Facebook if YouTube drops). Notify Pastor Kabby.</td><td>Record locally in vMix; upload recording post-service</td></tr>
<tr><td>Audio dropout on stream (video fine)</td><td>Dante routing issue, Volt interface fault, vMix audio source lost</td><td>Check Dante routing on the PC. Check the Volt input signal. Reassign the audio source in vMix.</td><td>Reroute audio to stream PC via alternative output from the wing</td><td>Reduce stream to video only temporarily; restore audio ASAP</td></tr>
<tr><td>Feedback on FOH or monitors</td><td>Gain too high, mic too close to speaker, EQ issue</td><td>Pull offending channel fader immediately. Identify source. Reduce gain or apply EQ notch.</td><td>Mute channel temporarily, correct it, reinstate it</td><td>Physical separation of mic and speaker, if accessible</td></tr>
<tr><td>Dante network disruption / PC sleep / driver crash</td><td>Dante network disruption, PC sleep mode, driver crash</td><td>Check the Dante Controller routing. Restart REAPER session. Confirm the Dante card is active.</td><td>Restart Dante Virtual Soundcard/driver. Re-arm the tracks.</td><td>Record backup mix to alternate device (phone, portable recorder)</td></tr>
<tr><td>IEM/monitor &mdash; musician cannot hear</td><td>IEM transmitter off, wrong mix send, cable fault on wedge</td><td>Check IEM pack battery and receiver channel. Confirm the monitor send level on the Wing.</td><td>Switch musician to an alternate IEM pack or wedge position</td><td>Increase FOH spill as temporary reference; resolve after song ends</td></tr>
<tr><td>The console (Wing) freezes or crashes</td><td>Firmware bug, overloaded scene, hardware fault</td><td>Do not power off abruptly. Try a soft reset if available. Load last saved scene.</td><td>Full reboot of Wing &mdash; audio will drop briefly. Notify the pastor.</td><td>Use DL32's built-in outputs directly to amplifiers as emergency bypass</td></tr>
</table>

<h2>Post-Service Procedure</h2>
<h3>Closing Prayer</h3>
<p>At the conclusion of service, the audio team is expected to participate in or hold a closing prayer before beginning shutdown.</p>
<h3>Shutdown Checklist</h3>
<ul>
<li>Stop and save all REAPER multitrack recording sessions &mdash; confirm files are saved correctly before closing</li>
<li>Stop all active streams in vMix &mdash; confirm the stream has ended on all platforms</li>
<li>Save the Wing console scene/snapshot for the service</li>
<li>Power down equipment in reverse of startup sequence: monitors &rarr; amplifiers &rarr; console &rarr; stagebox &rarr; streaming PC</li>
<li>Return all handheld mics, IEM packs, and accessories to designated storage &mdash; confirm counts match</li>
<li>Coil and store all cables properly &mdash; do not leave cables on the floor or draped over equipment</li>
<li>Confirm all equipment is powered off and nothing is left running overnight</li>
<li>Check that the stage area and FOH area are clean and tidy before leaving</li>
</ul>

<h2>Incident &amp; Fault Reporting</h2>
<p>All technical faults, equipment issues, near-misses, and unusual events that occur during service must be reported after the service. This is not optional. Reports must be posted in the unit WhatsApp/Telegram group and include:</p>
<ul>
<li>What happened (description of the fault or incident)</li>
<li>When it occurred (during which part of the service)</li>
<li>What action was taken (how it was resolved or attempted)</li>
<li>The outcome (was it resolved? did it affect the service or broadcast?)</li>
<li>Any equipment that may need attention, replacement, or repair</li>
</ul>
<p><strong>Escalation:</strong> Where a fault involves damaged equipment, a recurring problem, or a significant impact on a service or broadcast, it must be escalated directly to Pastor Kabby in addition to the group post.</p>

<h2>Unit Information &amp; Updates</h2>
<ul>
<li>Every Audio Unit member is required to stay current on all unit updates &mdash; input list changes, new equipment, software updates, procedure changes</li>
<li>Updates are communicated through the unit WhatsApp/Telegram group &mdash; it is each member's responsibility to read and acknowledge updates promptly</li>
<li>Ignorance of a communicated update is not an acceptable excuse during service</li>
<li>Members must also stay informed on broader Winepress Department communications and church-wide announcements affecting service operations</li>
</ul>

<h2>Conduct Standards for On-Duty Members</h2>
<ul>
<li>Members must remain at their designated station for the full duration of the service unless relieved</li>
<li>Mobile phone use during service is restricted to unit communication and stream monitoring only &mdash; no social media or personal browsing while on duty</li>
<li>Members must dress appropriately and in line with the church's dress standard when on duty</li>
<li>No food or drinks near equipment during service</li>
<li>Members must be spiritually engaged &mdash; you are a minister, not a technician; the quality of your work is an act of worship</li>
<li>Extended services and programmes require the same standard of alertness and professionalism at hour five as at hour one &mdash; fatigue is not a reason to reduce quality</li>
</ul>
"""

VIDEO_UNIT = """
<p>Operating under the direction of Bro Anthony Mordi, the Video Unit functions as the visual broadcasting arm and the archival memory of Layers of Truth Church. The objective is to produce cinematic, distraction-free visual broadcasts that accurately capture the events in the auditorium while maintaining a robust post-production pipeline for digital evangelism.</p>

<h2>Administrative Schedule &amp; Rostering</h2>
<p>Because Sunday, Tuesday, and Thursday are dedicated service days, the unit requires dedicated off-days for planning, review, and training.</p>
<ul>
<li><strong>Weekly Meeting 1 (Monday &mdash; Post-Production &amp; Review):</strong> reviewing the Sunday broadcast, assigning excerpt editing tasks, planning creative videos for the upcoming week</li>
<li><strong>Weekly Meeting 2 (Saturday &mdash; Pre-Service Prep &amp; Training):</strong> gear checks, battery charging, formatting SD cards, network testing, technical training</li>
<li><strong>Camera Timetable Preparation:</strong> the monthly roster must be drafted and published by the final Saturday of the preceding month, explicitly assigning: Primary Camera Operator (Canon R5C), Roving Camera Operator (Sony FS5), vMix/Switcher Director, and Data Wrangler (post-service offloading)</li>
</ul>

<h2>Hardware &amp; Streaming Architecture</h2>
<h3>Camera Operations &amp; Switching Workflow</h3>
<ul>
<li><strong>Primary Camera:</strong> Canon R5C with a 70mm-200mm lens, mounted on a tripod for stable pulpit and wide shots &mdash; sent via a 50-metre HDMI cable directly to the switcher</li>
<li><strong>Mobile/Roving Camera:</strong> Sony FS5 with a 24mm-240mm lens for dynamic movement and alternate angles &mdash; transmits wirelessly via a Hollyland Mars 400 Pro transmitter (SDI out from camera; HDMI out at receiver into the switcher)</li>
<li><strong>Switching &amp; Graphics:</strong> camera feeds route into an ATEM Mini Pro hardware switcher. Broadcast encoding and graphics integration are handled via vMix software. Live lyric projection is received over the local network via NDI from the Projection Unit, providing clean alpha-channel overlays.</li>
</ul>
<h3>Network &amp; Platform Protocols</h3>
<ul>
<li><strong>Uplink:</strong> an MTN 5G router, hardwired via Ethernet directly into the primary streaming desktop to prevent wireless packet loss</li>
<li><strong>YouTube Output (RTMP):</strong> the primary broadcast goes live to the official Layers of Truth YouTube account via the Brave browser. The stream thumbnail must be prepared by the Graphics Unit and applied before the service countdown begins.</li>
<li><strong>Facebook Output:</strong> pushed to Pastor Doyin Akerele's personal Facebook account. Strict protocol: the Facebook stream does not go live until Pastor Doyin approaches the pulpit to begin his segment.</li>
</ul>

<h2>Pre-Service Operations</h2>
<ol>
<li><strong>Call Time:</strong> all scheduled operators must arrive exactly 90 minutes before the service start time</li>
<li><strong>Gear Check:</strong> format all SD cards in-camera; ensure all batteries (cameras and Hollyland transmitters) are at 100%</li>
<li><strong>White Balance &amp; Colour Match:</strong> primary and roving cameras must be white-balanced to the stage lighting</li>
<li><strong>Network &amp; Audio Sync Check:</strong> verify the MTN 5G router Ethernet connection; confirm audio levels from the sound desk are peaking correctly in vMix; verify the NDI connection with the projection unit</li>
</ol>

<h2>In-Service Operations</h2>
<ol>
<li><strong>Director's Call:</strong> the vMix operator acts as broadcast director, dictating which camera is live and warning the roving operator before taking their feed</li>
<li><strong>Primary Camera Duty:</strong> maintain a locked, clear, focused shot of the altar at all times &mdash; do not reframe or adjust focus while live</li>
<li><strong>Roving Camera Duty:</strong> capture dynamic B-roll, crowd reactions, worship moments, alternate altar angles &mdash; never cross the primary camera's line of sight; ensure focus is sharp before informing the director the shot is ready</li>
<li><strong>Graphic Overlays:</strong> NDI lyric overlays must come down immediately when the congregation stops singing; lower thirds (names, scriptures) must be double-checked for spelling before pushing live</li>
</ol>

<h2>Post-Service Data Management</h2>
<p>Following the service, data security is the immediate priority before any editing begins.</p>
<ol>
<li><strong>Card Collection:</strong> all SD cards from the Canon R5C and Sony FS5 must be immediately surrendered to the designated Data Wrangler</li>
<li><strong>Hard Drive Offloading:</strong> raw footage must be ingested into both the central NAS array AND a secondary backup external hard drive</li>
<li><strong>Folder Taxonomy:</strong> files organized using YYYY-MM-DD_ServiceType (e.g. 2026-06-28_SundayService)</li>
<li><strong>Format Clearance:</strong> SD cards are only formatted prior to the next service, never immediately after offloading, to serve as a tertiary backup during the week</li>
</ol>

<h2>Post-Production Workflow</h2>
<ol>
<li><strong>Editing of Excerpts:</strong> the team reviews the broadcast to identify high-impact moments, prophetic words, and key teachings &mdash; clipped, color-graded, formatted for vertical/horizontal social media, subtitled, and delivered for distribution</li>
<li><strong>Editing of Creative Videos:</strong> recap reels, event promotional videos, intro bumpers, documentary-style church updates</li>
<li><strong>Documents &amp; Content Generation:</strong> drafting media reports, updating lower-third templates, managing the video archive database, creating visual presentation documents</li>
</ol>

<h2>Troubleshooting &amp; Emergency Operations</h2>
<ul>
<li><strong>Network &amp; Streaming Failures (Packet Loss):</strong> verify the physical Ethernet connection first. If the ISP drops entirely, initiate the multi-internet source failover protocol &mdash; switch the stream to the backup network (e.g. Starlink or TP-Link Omada router)</li>
<li><strong>Audio Distortion or Clipping:</strong> do not immediately rely on digital software reduction &mdash; physically check the audio capture interface and ensure the pad knob is engaged to attenuate the incoming hardware signal</li>
<li><strong>Wireless Video Drops (Hollyland Mars 400 Pro):</strong> the roving operator must immediately inform the director via comms; the director locks the Canon R5C live while the roving operator checks line-of-sight, battery levels, and the SDI output cable</li>
<li><strong>NDI/Graphics Connection Failure:</strong> the vMix operator should first refresh the NDI input source; if it fails to reconnect, verify with the projection unit that their computer hasn't disconnected from the shared network</li>
<li><strong>Physical Hardware Malfunctions:</strong> affected equipment must be safely taken out of the live rotation and the director relies on the remaining functional camera. Log the faulty gear in the post-service report so replacement parts can be ordered before the next service.</li>
</ul>
"""

VIDEO_CHECKLIST = """
<h2>Part 1: All Video Unit Staff (T-Minus 90 Minutes)</h2>
<ul>
<li>Call Time: all scheduled operators are present in the auditorium</li>
<li>Briefing: confirm today's order of service, key moments, and any special announcements with the Unit Director</li>
<li>Comms Check: distribute communication headsets and perform a mic check for clear two-way communication between the director and operators</li>
</ul>

<h2>Part 2: Camera Operators</h2>
<h3>Primary Camera (Canon R5C &mdash; Tripod)</h3>
<ul>
<li>Power &amp; Media: insert a formatted SD card and confirm the battery is fully charged (or continuous power is securely connected)</li>
<li>Signal Check: confirm the 50-metre HDMI cable is securely connected and routing successfully to the ATEM Mini Pro</li>
<li>Exposure &amp; Focus: set exposure for the pulpit lighting; frame and lock the wide/pulpit shot; ensure focus is dialed in perfectly</li>
<li>White Balance: perform a custom white balance to match the stage lighting</li>
</ul>
<h3>Roving Camera (Sony FS5 &mdash; Mobile)</h3>
<ul>
<li>Power &amp; Media: insert a formatted SD card; check both camera and Hollyland Mars 400 Pro transmitter battery levels (must be at 100%)</li>
<li>Signal Check: ensure the SDI out from the camera is securely connected to the Hollyland transmitter; confirm a clean wireless feed to the receiver/switcher</li>
<li>Exposure &amp; White Balance: set exposure for stage lighting and perform a custom white balance, visually matching the Canon R5C feed on the director's monitor</li>
<li>Rig Safety Check: ensure lens, handles, and transmitter are tightly secured to prevent drops or shifts during movement</li>
</ul>

<h2>Part 3: vMix Director &amp; Switcher (T-Minus 60 Minutes)</h2>
<ul>
<li>Hardware Boot: power on the ATEM Mini Pro, the primary streaming desktop, and all monitors</li>
<li>Network Integrity: verify the MTN 5G router is powered on and connected via hardwired Ethernet; run a speed test to confirm uplink stability</li>
<li>Input Verification: confirm Camera 1 (Canon R5C) is receiving a clean signal; confirm Camera 2 (Sony FS5) is receiving a clean wireless signal with no artifacting</li>
<li>Audio Sync &amp; Levels: verify the incoming feed from the sound desk; ensure audio is peaking in the safe green/yellow zone; confirm the pad knob is engaged if the signal is too hot</li>
<li>NDI &amp; Graphics: confirm the NDI connection with the Projection Unit; display a test lyric slide to verify the alpha-channel overlay is clean and correctly positioned</li>
<li>Lower Thirds: pre-load and spell-check all necessary graphics (speaker names, scripture templates, sermon title)</li>
</ul>

<h2>Part 4: Stream Initiation (T-Minus 15 Minutes)</h2>
<ul>
<li>YouTube Prep: apply the custom stream thumbnail provided by the Graphics Unit in YouTube Studio via the Brave browser</li>
<li>Stream Key Check: verify the RTMP keys are correctly slotted in vMix for both YouTube and Facebook destinations</li>
<li>Go Live (YouTube Only): push the stream live to the Layers of Truth YouTube account and start the pre-service countdown timer/bumper</li>
<li>Audio Monitor: listen to the live YouTube stream on a separate device (with headphones) to ensure audio is broadcasting clearly without desync or distortion</li>
<li>Facebook Standby: keep Pastor Doyin Akerele's personal Facebook stream queued and on standby, ready to push live the moment he approaches the pulpit</li>
</ul>
"""

GRAPHICS_UNIT = """
<p>Operating under the leadership of Bro Joshah, the Graphics Unit functions as the internal visual branding agency for Layers of Truth Church, translating organizational concepts, sermon series, and service information into compelling, high-quality visual content that reflects the excellence and spiritual weight of the ministry.</p>

<h2>Core Deliverables &amp; Production Schedule</h2>
<p><strong>Note on thumbnails:</strong> Stream thumbnails must be exported at 1920x1080 resolution (under 2MB) and delivered directly to the Video Unit at least 24 hours before the service so they can be loaded into YouTube Studio prior to the countdown.</p>
<table>
<tr><th>Event / Deliverable</th><th>Target Platform</th><th>Internal Deadline</th></tr>
<tr><td>Sunday Worship Service</td><td>Social Media Flyer, Stream Thumbnail</td><td>Thursday, 5:00 PM</td></tr>
<tr><td>Tuesday Bible Study</td><td>Social Media Flyer, Stream Thumbnail</td><td>Monday, 9:00 AM</td></tr>
<tr><td>Thursday Bible Study</td><td>Social Media Flyer</td><td>Tuesday, 5:00 AM</td></tr>
</table>

<h2>Brand Governance &amp; Visual Identity</h2>
<ul>
<li><strong>Typography:</strong> clean, modern, highly legible. Avoid decorative, overly script-heavy, or distressed fonts for primary information (time, date, location). Font hierarchy must clearly separate the event title from secondary details.</li>
<li><strong>Photographic Standards:</strong> only high-resolution, professionally captured photographs of staff, leadership, or congregation may be used. Stock imagery of people is prohibited unless explicitly authorized.</li>
<li><strong>Visual Padding (Safe Zones):</strong> respect the safe zones of each target platform &mdash; vital text must not be cut off by Instagram's 1:1 grid crop or YouTube's UI elements.</li>
<li><strong>Logo Integrity:</strong> the logo must never be stretched, recoloured outside the approved brand palette, or placed over cluttered backgrounds without proper contrast.</li>
</ul>

<h2>In-Service Operations: Real-Time Quote Generation</h2>
<p>A unique, fast-paced responsibility of the Graphics Unit is real-time generation of sermon quotes during Sunday and special services, requiring high focus and rapid execution.</p>
<ol>
<li><strong>Active Listening &amp; Extraction:</strong> the on-duty designer actively listens to the speaker and extracts profound, encapsulating statements verbatim.</li>
<li><strong>Typesetting &amp; Template Application:</strong> the quote is immediately typeset into a pre-approved, blank quote graphic template, with the speaker's name and date accurately credited.</li>
<li><strong>Internal Quality Assurance:</strong> before exporting, the designer must perform a strict spell-check &mdash; verify biblical references, punctuation, and exact phrasing.</li>
<li><strong>Handoff to Publicity:</strong> the finalized graphic is exported in the required format (e.g. 4:5 for Instagram/Facebook) and forwarded directly to the Publicity Team via the designated live-service communication channel.</li>
</ol>

<h2>File Management &amp; Archiving</h2>
<ul>
<li><strong>Folder Structure:</strong> all projects saved on the central NAS or shared cloud drive, never exclusively on a designer's local desktop</li>
<li><strong>Naming Conventions:</strong> YYYY-MM-DD_ProjectName_Version (e.g. 2026-06-28_SundayFlyer_v2.psd)</li>
<li><strong>Asset Handoff:</strong> when a project is complete, the final editable source file (PSD, AI) is saved alongside the exported delivery files (PNG, JPEG) so elements can be repurposed by the Video Unit if needed</li>
</ul>

<h2>The Approval Pipeline</h2>
<ol>
<li><strong>Drafting:</strong> designer completes the initial concept</li>
<li><strong>Internal Review:</strong> Bro Joshah reviews for brand alignment, visual balance, and aesthetic quality</li>
<li><strong>Content QA:</strong> the graphic is checked for accurate times, dates, spelling, and correct speaker titles</li>
<li><strong>Final Release:</strong> once approved, the graphic is distributed to the publicity team or the video unit</li>
</ol>
"""

GRAPHICS_CHECKLIST = """
<h2>1. Essential Information (The "Must-Haves")</h2>
<ul>
<li>Church Identity: the official logo is present, clear, and not distorted or stretched</li>
<li>Event Title/Theme: prominent and easy to read at a glance</li>
<li>Head Steward's Name: Pastor Doyin Akerele's name is included and spelled correctly, with the appropriate title</li>
<li>Guest Ministers (if applicable): names and titles spelled correctly, with high-quality, approved photos</li>
<li>Date: day of the week, month, and date are correct (e.g. "Sunday, 28th June 2026")</li>
<li>Time: start time clearly indicated (include AM/PM and time zone for major online broadcasts)</li>
<li>Address: physical location spelled correctly in full, without confusing abbreviations</li>
<li>Digital Location / CTA: streaming platforms and social media handles are included</li>
</ul>

<h2>2. Brand &amp; Visual Governance</h2>
<ul>
<li>Typography Hierarchy: the most important information (theme, date, time) stands out; decorative fonts are NOT used for critical information</li>
<li>Photographic Quality: only high-resolution, professionally captured images are used; masking around hair and shoulders is clean with no jagged edges</li>
<li>Colour Contrast: text is easily legible against the background; dark overlays or drop shadows used if text sits on busy imagery</li>
<li>Logo Integrity: the logo contrasts well with the background and respects the brand colour palette</li>
</ul>

<h2>3. Formatting &amp; Safe Zones</h2>
<ul>
<li>Aspect Ratio: the canvas size matches the intended platform (e.g. 4:5 for Instagram feed, 16:9 for screen projection/thumbnails)</li>
<li>Visual Safe Zones: crucial text is kept away from the extreme edges so it isn't cropped by Instagram's 1:1 grid preview or screen bezels</li>
<li>Clutter Check: the design breathes; unnecessary elements or excessive text have been removed</li>
</ul>

<h2>4. Final Export &amp; Handoff</h2>
<ul>
<li>Spell Check: every word proofread (double-check days match dates &mdash; e.g. ensuring the 28th is actually a Sunday)</li>
<li>File Format: exported in the correct format (high-quality PNG or JPEG for social media)</li>
<li>File Naming: saved using the standard naming convention (e.g. YYYY-MM-DD_EventName_Flyer.png)</li>
<li>Source File Saved: the layered master file (PSD/AI) is saved to the central unit drive or NAS for future adjustments</li>
</ul>
"""

PROJECTION_UNIT = """
<p>Under the technical leadership of Sis Immanuella Saliu, the Projection Unit bears responsibility for capturing, formatting, and distributing the full spectrum of text, scriptures, lyrics, and media elements across the sanctuary's visual ecosystem &mdash; providing absolute visual clarity of the spoken and written word and a synchronized, immersive experience across both physical displays and the online broadcast.</p>
<p>A core principle of this SOP is that visual projection during a live service is not a mechanical task; it demands constant intuitive alertness, confident decision-making, and readiness to act beyond standard procedure when the situation demands it.</p>
<p><strong>Scope:</strong> Sunday, Tuesday, and Thursday services. <strong>Target Audience:</strong> Projection Unit Personnel.</p>

<h2>Reporting &amp; Setup Times</h2>
<table>
<tr><th>Service Type</th><th>Report Time</th><th>Setup Window</th></tr>
<tr><td>Sunday Service</td><td>1 hour before service start</td><td>Full 60-minute setup, network sync, and database audit</td></tr>
<tr><td>Weekday Service</td><td>30 minutes before service start</td><td>30-minute hardware initialization and screen calibration</td></tr>
<tr><td>External / Outside Auditorium Programme</td><td>As directed, with mandatory inventory check before departure</td><td>Variable &mdash; inventory must be completed and signed off before load-out</td></tr>
</table>
<p><strong>Lateness Policy:</strong> Arriving after the designated report time without prior notification to Apostle Colosse or Sister Immanuella Saliu is a conduct issue.</p>

<h2>Pre-Service Procedure</h2>
<h3>Prayer</h3>
<p>Before any technical work begins, the on-duty projection team must pray together. This is not optional.</p>
<h3>Pre-Service Setup Checklist</h3>
<h4>Hardware &amp; Signal Path</h4>
<ul>
<li>LED Wall Power Sequence: power on the main LED screen modules, verifying the middle and both side LED walls are fully active and displaying stable panels</li>
<li>Video Processor Calibration: turn on the primary video processor for the middle LED wall and independent processors for the side LED walls, confirming zero system errors</li>
<li>Extender Verification: securely connect all video processors to the hardware receivers of the 150m video extenders</li>
<li>Connection Integrity Check: verify every cable, connector, and signal line is tightly secured &mdash; once locked down, nothing should be moved or unplugged</li>
</ul>
<h4>Power Management &amp; Staging Area</h4>
<ul>
<li>TVs &amp; Inverter Power: turn on all sanctuary TVs, plugged tightly into the extension strip connected to the inverter</li>
<li>Laptops &amp; Extenders: confirm all presentation laptops are charging and power adapters for the video extenders are plugged strictly into inverter tracks</li>
<li>No Phone Charging: absolutely no personal phones charged on these critical technical extensions</li>
<li>Standing Fan: plug the station's standing fan directly into the wall socket (direct grid power), never into the inverter lines</li>
</ul>
<h4>Screen Sync &amp; Software Configuration</h4>
<ul>
<li>Verify the streaming laptop and the NDI-sending laptop are connected to the exact same network router before launching EasyWorship</li>
<li>Primary Side LED Integration: run Resolume and pull the live video feed from the video unit's streaming system (vMix/OBS) via NDI</li>
<li>Fallback Side LED Setup: if the NDI feed fails, connect the side LED video processors directly to the Video Unit system to extend the live camera feed</li>
<li>Display Synchronization: scripture/lyrics for the main LED, NDI feeds for side LEDs, the online broadcast, and the Minister's TV must all run from the exact same system for zero-delay matching</li>
</ul>
<h4>Visual Discipline &amp; Ambience</h4>
<ul>
<li>Early Boot-Up: power on screens well before service &mdash; congregants must see active visual designs, never a black or blank screen</li>
<li>Lighting Alignment: work with the lighting engineer so background loops match the room's live stage lighting and mood</li>
<li>Wardrobe Colour Range Matching: match display designs to the colour range worn by ministers and team on stage</li>
<li>Distraction-Free Transitions: change loops and graphics smoothly and intentionally &mdash; avoid sudden or jarring shifts</li>
</ul>
<h4>Database &amp; Communication Audit</h4>
<ul>
<li>Mandatory Translation Checklist: confirm the following are loaded and ready &mdash; KJV, NLT, NIV, MSG, AMP, BBE, BSB, ERV, DARBY, YOR, PID, NKJV, NASB, TPT, HAU</li>
<li>Database Synchronization: match all laptop databases to the last used configurations</li>
<li>Backup Connectivity: connect backup laptops to the internet with WhatsApp open for real-time text updates during the sermon</li>
<li>Audio Monitoring: secure XLR cables to the audio patress box and plug in your monitoring earpiece to hear the minister clearly</li>
</ul>
<h3>External / Outside Auditorium Programmes</h3>
<ul>
<li>A full equipment inventory must be taken before load-out &mdash; every item, extender, and cable must be listed and verified</li>
<li>The inventory list must be signed off by the on-duty member and submitted to Sister Immanuella Saliu or a designated leader before departure</li>
<li>Upon return, a post-event inventory must confirm all items are returned in the same pristine condition</li>
<li>Any missing or damaged items must be reported immediately to leadership and logged in the unit communication group</li>
</ul>

<h2>In-Service Operation</h2>
<h3>Station Responsibilities</h3>
<table>
<tr><th>Station / Role</th><th>Responsibilities During Service</th></tr>
<tr><td>Operator 1: Suggestive TV</td><td>Manages a dedicated laptop to quickly look up and suggest scriptures that match the immediate line of thought and spontaneous sermon notes of the minister.</td></tr>
<tr><td>Operator 2: Main System</td><td>Manages the main laptop handling EasyWorship, NDI output generation, and the primary live feed to the minister's TV. Displays lyrics with a strict two-line rule.</td></tr>
<tr><td>Operator 3: Middle LED / Resolume</td><td>Manages the high-capacity laptop running Resolume &mdash; triggers, background media loops, side-wall screen splits during the sermon, syncing visual ambience with stage lighting.</td></tr>
<tr><td>Dedicated Monitor Operator</td><td>Stationed near the minister's TV monitor. Sole responsibility is actively watching the display, investigating any power or signal loss instantly, and alerting the table crew.</td></tr>
</table>

<h3>The Intuitive Operator Standard</h3>
<p><strong>This is the most important section of this SOP.</strong></p>
<p><strong>Core Principle: Think, Then Act.</strong> Every Projection Unit member on duty is expected to follow this SOP and all standard procedures first. However, if every standard option has been exhausted and the problem is still unresolved &mdash; especially during a live service where stopping is not an option &mdash; the member is authorized and expected to make an intuitive, informed, independent decision to resolve the situation. Hesitation in a live service costs the congregation and the broadcast. Own your station.</p>
<ul>
<li><strong>Constant awareness</strong> &mdash; know at all times what's happening on stage, the broadcast lower thirds, and sanctuary displays</li>
<li><strong>Anticipation</strong> &mdash; read the service; track the minister's verbal cues to cue scriptures before they are fully cited</li>
<li><strong>Calm under pressure</strong> &mdash; technical faults happen; resolve them quietly and quickly</li>
<li><strong>Willingness to go off-script</strong> &mdash; if standard troubleshooting fails, trust your training, utilize fallback layouts, keep text flowing</li>
<li><strong>Long-service endurance</strong> &mdash; remain alert, fast, and focused for the full duration without compromise</li>
</ul>

<h3>Communication Protocol &amp; Live Text Rules</h3>
<ul>
<li>All communication between duty members must be discreet &mdash; hand signals, earpiece talkback, or quiet WhatsApp cues only</li>
<li>Do not walk away from the table without notifying another duty member to cover</li>
<li><strong>Two-Line Rule:</strong> display exactly 2 lines of lyrics on the screens at a time to keep text clean and highly scannable</li>
<li><strong>Capitalization for Online:</strong> every song displayed online must be written completely in ALL CAPITAL LETTERS for clear broadcast visibility</li>
<li><strong>Local Dialect Translations:</strong> whenever a local dialect song is raised, type and include its English translation underneath the text instantly</li>
<li><strong>Shift Rotation:</strong> follow the formal schedule for designated shifts on the laptops to prevent fatigue and keep execution fast</li>
</ul>

<h2>Fault Response: Real-Time Decision Framework</h2>
<blockquote><strong>Real example &mdash; intuitive decision in action:</strong> A high-capacity laptop running Resolume suffers an unexpected system freeze during the sermon. The middle LED wall goes blank, disrupting the service environment. Standard check: attempt a soft reset of the software or re-plug the 150m extender link. If unresolved: instantly drop down to the 2-laptop configuration &mdash; switch EasyWorship's secondary output to act as the main output, routing it directly to the middle LED using high-quality, static backgrounds instead of heavy video loops, and route side LEDs directly to the back video unit desktop. This off-the-book pivot keeps the sanctuary visually alive. It is the correct call.</blockquote>
<table>
<tr><th>Fault Scenario</th><th>Likely Cause</th><th>First Response</th><th>Escalation</th><th>If All Fails</th></tr>
<tr><td>The minister's TV drops / goes off</td><td>Loose power cable on inverter track; extender receiver signal dropout</td><td>A dedicated monitor operator investigates TV power status and instantly alerts table crew.</td><td>Check the short HDMI link and ensure the USB power cable is secure in the TV slot.</td><td>Pivot reference target; rely entirely on sanctuary LED walls for the minister's view</td></tr>
<tr><td>High-capacity laptop fails / freezes</td><td>Hardware limitation: overloaded video scene or loop crash</td><td>Drop to 2 laptops on the control table running a unified EasyWorship configuration.</td><td>Re-route the main output to Main LED, alternate to the stream, and foldback to Side LEDs.</td><td>Deploy high-quality, unique still backgrounds; eliminate heavy video loops entirely</td></tr>
<tr><td>Side LED NDI network stream fails</td><td>Network switch disconnect, router glitch, Resolume input drop</td><td>Check local network router connections and verify common network switch configuration.</td><td>Deploy fallback setup: connect side LED processors directly to the main video unit system.</td><td>Pull the live camera feed straight from the video unit desktop to extend to side walls</td></tr>
<tr><td>Song raised is missing from database</td><td>New or spontaneous song selection by the praise leader</td><td>Type the song lyrics out with immediate alacrity directly into a live slide.</td><td>Pull stanza text from the backup laptop connected to the internet via WhatsApp/search.</td><td>Project key chorus text lines instantly in ALL CAPS to guide the congregation</td></tr>
<tr><td>Screen flicker or cut out on hung TVs</td><td>Cat6 cable length degradation; extender signal loss</td><td>Check the 60m extender transmitter connection at the control table.</td><td>Power-cycle the micro-USB power interface at the TV receiver side.</td><td>Temporarily mirror the main output display link until a break in service</td></tr>
</table>

<h2>Post-Service Procedure</h2>
<h3>Closing Prayer</h3>
<p>At the conclusion of service, the projection team is expected to participate in a closing prayer before beginning shutdown.</p>
<h3>Shutdown Checklist</h3>
<ul>
<li>System Logging: stop and save all active EasyWorship schedules and updates</li>
<li>Console &amp; Media State: close Resolume and power down the dedicated NDI broadcast feeds</li>
<li>Power Down Sequence: video processors &rarr; LED walls &rarr; TV extenders &rarr; projection laptops</li>
<li>Storage &amp; Accountability: return all specialized hardware, short HDMI adapters, and USB power lines to designated storage &mdash; confirm counts match</li>
<li>Cable Discipline: coil and store all table cables neatly &mdash; do not leave lines tangled on the floor</li>
<li>Sanctuary Check: ensure the control table, front processor areas, and stage spaces are clean and tidy before exiting</li>
</ul>

<h2>Incident &amp; Fault Reporting</h2>
<p>All technical faults, equipment issues, near-misses, and unusual events must be reported after service. Reports must be posted in the unit communication group and include what happened, when it occurred, what action was taken, the outcome, and any hardware or network lines requiring immediate repair or database sync.</p>
<p><strong>Escalation:</strong> where a fault involves physically damaged gear, recurring network drops, or an extended visual blackout affecting the broadcast, it must be escalated directly to Sister Immanuella Saliu and Apostle Colosse.</p>

<h2>Unit Information &amp; Updates</h2>
<p>Every Projection Unit member is required to stay current on all unit updates &mdash; mandatory translation list changes, software patches, network routing updates. Updates are communicated through the unit group channel; it is each member's responsibility to read and acknowledge updates promptly. Ignorance of an update is not an acceptable excuse during service.</p>

<h2>Conduct Standards for On-Duty Members</h2>
<ul>
<li>Only 2 or 3 laptops and exactly 3 operators are permitted at the control table once the service begins</li>
<li>Mobile phone use during service is strictly restricted to unit text coordination and broadcast stream monitoring &mdash; no personal browsing or social media on duty</li>
<li>No food or drinks permitted near the laptops, extenders, or processors at any time</li>
<li>Every member must fulfil their post-service Scripture Reference &amp; Bible Book Documentation task to track sermon references, building the personal word base required to follow the minister at speed</li>
<li>Members must be spiritually engaged &mdash; you are a minister, not just a technician; the quality and speed of your visual execution is a direct act of worship</li>
</ul>
"""

FACILITIES = """
<p>In the context of operating high-end digital media equipment in Kaduna, Nigeria, electrical power management is not a secondary facilities concern; it is the absolute foundational requirement for the Media Department's continued existence.</p>

<h2>Power Redundancy &amp; Safety Protocols</h2>
<p>Before any new piece of equipment is integrated into the media rig, a strict electrical load calculation must be performed. This ensures the total current draw does not exceed the capacity of the specific distribution boards, preventing electrical fires or system-wide tripping during a service.</p>
<p>To insulate the digital workflow from the municipal grid, every single critical component must be connected to a pure sine-wave Uninterruptible Power Supply (UPS). This provides a critical, clean buffer window during municipal power failures, preventing data corruption and hardware damage. The facility relies on heavy-duty inverters and robust backup generators to sustain operations during extended outages.</p>

<h2>The Maintenance Culture Doctrine</h2>
<p>The Media Department enforces a rigid facility management doctrine based on six pillars: functionality, cost-effectiveness, health and safety, ambience, longevity, and value retention. The maintenance strategy is divided into three actionable, highly enforced categories:</p>
<ul>
<li><strong>Preventive Maintenance:</strong> scheduled servicing to prevent breakdowns (e.g. dusting vents, managing thermal buildup)</li>
<li><strong>Corrective Maintenance:</strong> immediate repair protocols. A broken cable or faulty port must be replaced before the next service &mdash; "deferred maintenance" is strictly prohibited</li>
<li><strong>Predictive Maintenance:</strong> prompted by internal equipment parameters or digital diagnostics</li>
</ul>
"""

TIMELINES = """
<h2>Saturday Setup</h2>
<p>All unit personnel handle the Sunday service setup on Saturday at 6:00 PM. Prior to setup, the head of the unit or a designated member shares a brief exhortation reflecting on the Head Steward's teaching from the previous service.</p>

<h2>The Sunday Service Sequence (9:00 AM)</h2>
<p>To ensure consistency and eliminate pre-service chaos, the Media Department operates on rigid, non-negotiable timelines for all standard gatherings.</p>
<table>
<tr><th>Time</th><th>Milestone</th></tr>
<tr><td>07:30 AM</td><td>Departmental Call Time &mdash; all rostered media personnel arrive</td></tr>
<tr><td>07:45 AM</td><td>Power Up &amp; Routing Verification &mdash; systems powered on sequentially; internet uplinks (MTN 5G) tested; Dante routing verified by audio</td></tr>
<tr><td>08:00 AM</td><td>Comprehensive Sound Check &mdash; the audio unit conducts a full line check, multitrack DAWs armed</td></tr>
<tr><td>08:00 AM</td><td>Final Production Briefing &mdash; rundown of the service flow with the media director</td></tr>
<tr><td>08:20 AM</td><td>Stream Pre-Live State &mdash; the video unit initiates the YouTube broadcast using the thumbnail from the graphics unit; Facebook streaming remains offline</td></tr>
<tr><td>08:28 AM</td><td>The broadcast initiates with a two-minute countdown before transitioning to a welcome and preparation segment featuring two presenters</td></tr>
<tr><td>08:58 AM</td><td>Multitrack Recording Initiates &mdash; audio hits record precisely 2 minutes before the service starts</td></tr>
<tr><td>09:00 AM</td><td>Service Commences &mdash; the countdown reaches zero</td></tr>
<tr><td>Speaker Commencement</td><td>As Pastor Doyin Akerele steps up to speak, the Video Unit initiates the secondary livestream to his personal Facebook account</td></tr>
<tr><td>Post-Service</td><td>Multitrack isolation begins, raw footage is ingested to hard drive, and short-form content generation pipelines activate</td></tr>
</table>
"""

QA_CHECKLIST = """
<p>Before any promotional flyer, stream thumbnail, sermon quote, or visual asset is published, it must be routed to the Quality Assurance team to review for omissions, spelling errors, and overall design quality.</p>

<h2>Linguistic and Content Accuracy</h2>
<ul>
<li>Conduct a strict proofreading pass for spelling, grammar, and typography errors</li>
<li>Verify that no critical details (service times, dates, venue addresses, minister names) have been omitted</li>
<li>Double-check all scripture quotes against the source text to guarantee accuracy</li>
</ul>

<h2>Visual and Brand Alignment</h2>
<ul>
<li>Ensure correct and consistent usage of the organizational logo and official colour palettes</li>
<li>Confirm typography follows the established visual hierarchy (headlines stand out clearly from body text)</li>
<li>Verify all fonts are properly licensed and legible</li>
</ul>

<h2>Technical and Layout Quality</h2>
<ul>
<li>For digital uploads, ensure high-resolution exports to prevent pixelation or blurriness</li>
<li>Check alignment, ensure critical text is placed within designated safe zones (away from cropping edges on social media feeds)</li>
<li>Verify adequate contrast between text and background elements</li>
</ul>
"""


def seed_sop(apps, schema_editor):
    SOPCategory = apps.get_model('sop', 'SOPCategory')
    SOPPage = apps.get_model('sop', 'SOPPage')

    categories = [
        ('Organizational Overview', 1, [('Operational Core & Chain of Command', ORG_OVERVIEW, 1)]),
        ('Audio Unit', 2, [('Audio Unit SOP', AUDIO_UNIT, 1)]),
        ('Video Unit', 3, [
            ('Video Unit SOP', VIDEO_UNIT, 1),
            ('Video Unit Pre-Service Checklist', VIDEO_CHECKLIST, 2),
        ]),
        ('Graphics Unit', 4, [
            ('Graphics Unit SOP', GRAPHICS_UNIT, 1),
            ('Flyer QA Pre-Flight Checklist', GRAPHICS_CHECKLIST, 2),
        ]),
        ('Projection Unit', 5, [('Projection Unit SOP', PROJECTION_UNIT, 1)]),
        ('Facilities & Power Management', 6, [('Power Redundancy & Maintenance Culture Doctrine', FACILITIES, 1)]),
        ('Service Timelines & QA', 7, [
            ('Saturday Setup & Sunday Service Sequence', TIMELINES, 1),
            ('Post-Production & Quality Assurance Checklist', QA_CHECKLIST, 2),
        ]),
    ]

    for cat_name, cat_order, pages in categories:
        category = SOPCategory.objects.create(name=cat_name, order=cat_order)
        for title, content, page_order in pages:
            SOPPage.objects.create(category=category, title=title, content=content.strip(), order=page_order)


def unseed_sop(apps, schema_editor):
    SOPCategory = apps.get_model('sop', 'SOPCategory')
    SOPCategory.objects.filter(name__in=[
        'Organizational Overview', 'Audio Unit', 'Video Unit', 'Graphics Unit',
        'Projection Unit', 'Facilities & Power Management', 'Service Timelines & QA',
    ]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('sop', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_sop, unseed_sop),
    ]
