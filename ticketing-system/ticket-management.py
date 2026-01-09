#!/usr/bin/env python3
"""
IT Support Ticketing System
Full-featured ticket management with SLA tracking, escalation, and metrics
"""

import json
import datetime
from typing import List, Dict, Optional
from enum import Enum
from dataclasses import dataclass, asdict
import hashlib

class Priority(Enum):
    P1_CRITICAL = "P1 - Critical"
    P2_HIGH = "P2 - High"
    P3_MEDIUM = "P3 - Medium"
    P4_LOW = "P4 - Low"

class Status(Enum):
    NEW = "New"
    ASSIGNED = "Assigned"
    IN_PROGRESS = "In Progress"
    PENDING_USER = "Pending User Response"
    ESCALATED = "Escalated"
    RESOLVED = "Resolved"
    CLOSED = "Closed"

class Category(Enum):
    NETWORKING = "Network > Connectivity"
    HARDWARE = "Hardware > Desktop/Laptop"
    SOFTWARE = "Software > Applications"
    EMAIL = "Email > Outlook/Exchange"
    SECURITY = "Security > Access Control"
    CLOUD = "Cloud > AWS/Azure/O365"

@dataclass
class SLA:
    """Service Level Agreement targets"""
    response_minutes: int
    resolution_hours: int
    escalation_threshold: float  # % of resolution time before auto-escalate

SLA_TARGETS = {
    Priority.P1_CRITICAL: SLA(response_minutes=15, resolution_hours=4, escalation_threshold=0.5),
    Priority.P2_HIGH: SLA(response_minutes=60, resolution_hours=8, escalation_threshold=0.6),
    Priority.P3_MEDIUM: SLA(response_minutes=240, resolution_hours=24, escalation_threshold=0.7),
    Priority.P4_LOW: SLA(response_minutes=480, resolution_hours=72, escalation_threshold=0.8)
}

@dataclass
class Ticket:
    """Support ticket data structure"""
    ticket_id: str
    title: str
    description: str
    reporter: str
    reporter_email: str
    priority: Priority
    category: Category
    status: Status
    created_at: datetime.datetime
    updated_at: datetime.datetime
    assigned_to: Optional[str] = None
    resolved_at: Optional[datetime.datetime] = None
    closed_at: Optional[datetime.datetime] = None
    notes: List[str] = None
    attachments: List[str] = None
    kb_article: Optional[str] = None  # Link to KB article
    
    def __post_init__(self):
        if self.notes is None:
            self.notes = []
        if self.attachments is None:
            self.attachments = []
    
    def to_dict(self):
        """Convert ticket to dictionary for JSON serialization"""
        data = asdict(self)
        # Convert datetime objects to ISO format
        data['created_at'] = self.created_at.isoformat()
        data['updated_at'] = self.updated_at.isoformat()
        if self.resolved_at:
            data['resolved_at'] = self.resolved_at.isoformat()
        if self.closed_at:
            data['closed_at'] = self.closed_at.isoformat()
        # Convert enums to values
        data['priority'] = self.priority.value
        data['category'] = self.category.value
        data['status'] = self.status.value
        return data

class TicketingSystem:
    def __init__(self):
        self.tickets: Dict[str, Ticket] = {}
        self.ticket_counter = 1
    
    def generate_ticket_id(self) -> str:
        """Generate unique ticket ID"""
        ticket_id = f"INC-{self.ticket_counter:06d}"
        self.ticket_counter += 1
        return ticket_id
    
    def create_ticket(
        self,
        title: str,
        description: str,
        reporter: str,
        reporter_email: str,
        category: Category,
        priority: Optional[Priority] = None
    ) -> Ticket:
        """Create new support ticket"""
        
        # Auto-assign priority based on keywords if not specified
        if priority is None:
            priority = self._auto_assign_priority(title, description)
        
        ticket_id = self.generate_ticket_id()
        now = datetime.datetime.now()
        
        ticket = Ticket(
            ticket_id=ticket_id,
            title=title,
            description=description,
            reporter=reporter,
            reporter_email=reporter_email,
            priority=priority,
            category=category,
            status=Status.NEW,
            created_at=now,
            updated_at=now
        )
        
        self.tickets[ticket_id] = ticket
        
        # Auto-suggest KB article
        kb_article = self._suggest_kb_article(title, description, category)
        if kb_article:
            ticket.kb_article = kb_article
            ticket.notes.append(f"[SYSTEM] Suggested KB article: {kb_article}")
        
        # Log ticket creation
        print(f"✅ Ticket Created: {ticket_id}")
        print(f"   Title: {title}")
        print(f"   Priority: {priority.value}")
        print(f"   Reporter: {reporter}")
        if kb_article:
            print(f"   📚 Suggested KB: {kb_article}")
        
        return ticket
    
    def _auto_assign_priority(self, title: str, description: str) -> Priority:
        """Automatically assign priority based on keywords"""
        text = (title + " " + description).lower()
        
        # P1 Critical keywords
        p1_keywords = ["production down", "system outage", "critical", "emergency", 
                      "entire department", "trading floor", "surgery", "patient safety"]
        if any(keyword in text for keyword in p1_keywords):
            return Priority.P1_CRITICAL
        
        # P2 High keywords
        p2_keywords = ["urgent", "no internet", "email down", "vpn not working",
                      "cannot access", "blocking work", "high priority"]
        if any(keyword in text for keyword in p2_keywords):
            return Priority.P2_HIGH
        
        # P3 Medium keywords
        p3_keywords = ["slow", "intermittent", "sometimes", "workaround available"]
        if any(keyword in text for keyword in p3_keywords):
            return Priority.P3_MEDIUM
        
        # Default to P4 Low
        return Priority.P4_LOW
    
    def _suggest_kb_article(self, title: str, description: str, category: Category) -> Optional[str]:
        """Suggest relevant KB article based on ticket content"""
        text = (title + " " + description).lower()
        
        # Network > Connectivity suggestions
        if category == Category.NETWORKING:
            if "internet" in text or "no connection" in text or "offline" in text:
                return "KB-NET-001: How to Fix Sudden Loss of Internet Connection"
            elif "vpn" in text:
                return "KB-NET-002: VPN Connectivity Issues"
            elif "dns" in text or "can't resolve" in text:
                return "KB-NET-003: DNS Resolution Failures"
            elif "slow" in text or "latency" in text:
                return "KB-NET-004: Slow Network Performance"
            elif "wifi" in text or "wireless" in text:
                return "KB-NET-005: Wi-Fi Authentication Errors"
        
        # Hardware suggestions
        elif category == Category.HARDWARE:
            if "printer" in text:
                return "KB-HW-001: Printer Not Responding"
            elif "monitor" in text or "display" in text:
                return "KB-HW-002: Monitor Display Issues"
            elif "keyboard" in text or "mouse" in text:
                return "KB-HW-003: Keyboard/Mouse Malfunctions"
            elif "hard drive" in text or "disk" in text:
                return "KB-HW-004: Hard Drive Failures"
        
        # Email suggestions
        elif category == Category.EMAIL:
            if "outlook" in text or "send receive" in text:
                return "KB-EMAIL-001: Outlook Send/Receive Errors"
            elif "delayed" in text or "not delivered" in text:
                return "KB-EMAIL-002: Email Delivery Delays"
            elif "calendar" in text or "meeting" in text:
                return "KB-EMAIL-003: Calendar Sync Issues"
        
        # Security suggestions
        elif category == Category.SECURITY:
            if "locked out" in text or "account locked" in text:
                return "KB-SEC-001: Account Lockout Resolution"
            elif "password" in text or "reset" in text:
                return "KB-SEC-002: Password Reset Procedures"
            elif "mfa" in text or "authenticator" in text:
                return "KB-SEC-003: MFA Setup Troubleshooting"
        
        return None
    
    def assign_ticket(self, ticket_id: str, technician: str):
        """Assign ticket to technician"""
        if ticket_id not in self.tickets:
            raise ValueError(f"Ticket {ticket_id} not found")
        
        ticket = self.tickets[ticket_id]
        ticket.assigned_to = technician
        ticket.status = Status.ASSIGNED
        ticket.updated_at = datetime.datetime.now()
        ticket.notes.append(f"[SYSTEM] Assigned to {technician}")
        
        print(f"✅ Ticket {ticket_id} assigned to {technician}")
    
    def update_status(self, ticket_id: str, new_status: Status, note: Optional[str] = None):
        """Update ticket status"""
        if ticket_id not in self.tickets:
            raise ValueError(f"Ticket {ticket_id} not found")
        
        ticket = self.tickets[ticket_id]
        old_status = ticket.status
        ticket.status = new_status
        ticket.updated_at = datetime.datetime.now()
        
        # Record status change
        status_note = f"[SYSTEM] Status changed: {old_status.value} → {new_status.value}"
        ticket.notes.append(status_note)
        
        if note:
            ticket.notes.append(f"[TECHNICIAN] {note}")
        
        # Set resolved/closed timestamps
        if new_status == Status.RESOLVED and ticket.resolved_at is None:
            ticket.resolved_at = datetime.datetime.now()
        elif new_status == Status.CLOSED and ticket.closed_at is None:
            ticket.closed_at = datetime.datetime.now()
        
        print(f"✅ Ticket {ticket_id} status updated: {new_status.value}")
    
    def add_note(self, ticket_id: str, note: str, author: str):
        """Add note to ticket"""
        if ticket_id not in self.tickets:
            raise ValueError(f"Ticket {ticket_id} not found")
        
        ticket = self.tickets[ticket_id]
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        ticket.notes.append(f"[{timestamp}] {author}: {note}")
        ticket.updated_at = datetime.datetime.now()
        
        print(f"✅ Note added to ticket {ticket_id}")
    
    def check_sla_breach(self, ticket_id: str) -> Dict:
        """Check if ticket is approaching or breaching SLA"""
        if ticket_id not in self.tickets:
            raise ValueError(f"Ticket {ticket_id} not found")
        
        ticket = self.tickets[ticket_id]
        sla = SLA_TARGETS[ticket.priority]
        now = datetime.datetime.now()
        
        # Calculate elapsed time
        elapsed = now - ticket.created_at
        elapsed_minutes = elapsed.total_seconds() / 60
        elapsed_hours = elapsed_minutes / 60
        
        # Check response SLA (time to first response)
        response_breach = elapsed_minutes > sla.response_minutes
        response_pct = (elapsed_minutes / sla.response_minutes) * 100
        
        # Check resolution SLA
        resolution_breach = elapsed_hours > sla.resolution_hours
        resolution_pct = (elapsed_hours / sla.resolution_hours) * 100
        
        # Auto-escalate if needed
        should_escalate = (
            resolution_pct >= sla.escalation_threshold * 100
            and ticket.status not in [Status.RESOLVED, Status.CLOSED]
        )
        
        return {
            "ticket_id": ticket_id,
            "priority": ticket.priority.value,
            "elapsed_hours": round(elapsed_hours, 2),
            "response_sla": {
                "target_minutes": sla.response_minutes,
                "elapsed_minutes": round(elapsed_minutes, 2),
                "breach": response_breach,
                "percentage": round(response_pct, 1)
            },
            "resolution_sla": {
                "target_hours": sla.resolution_hours,
                "elapsed_hours": round(elapsed_hours, 2),
                "breach": resolution_breach,
                "percentage": round(resolution_pct, 1)
            },
            "should_escalate": should_escalate,
            "status": ticket.status.value
        }
    
    def calculate_mttr(self) -> float:
        """Calculate Mean Time To Resolution"""
        resolved_tickets = [
            t for t in self.tickets.values()
            if t.resolved_at is not None
        ]
        
        if not resolved_tickets:
            return 0.0
        
        total_resolution_time = sum(
            (t.resolved_at - t.created_at).total_seconds() / 3600
            for t in resolved_tickets
        )
        
        return round(total_resolution_time / len(resolved_tickets), 2)
    
    def calculate_fcr(self) -> float:
        """Calculate First Call Resolution rate"""
        resolved_tickets = [
            t for t in self.tickets.values()
            if t.status in [Status.RESOLVED, Status.CLOSED]
        ]
        
        if not resolved_tickets:
            return 0.0
        
        # FCR = tickets resolved without escalation or re-opening
        fcr_tickets = [
            t for t in resolved_tickets
            if Status.ESCALATED.value not in str(t.notes)
        ]
        
        return round((len(fcr_tickets) / len(resolved_tickets)) * 100, 1)
    
    def get_ticket_stats(self) -> Dict:
        """Get overall ticket statistics"""
        total = len(self.tickets)
        if total == 0:
            return {"message": "No tickets in system"}
        
        status_counts = {}
        for status in Status:
            count = len([t for t in self.tickets.values() if t.status == status])
            status_counts[status.value] = count
        
        priority_counts = {}
        for priority in Priority:
            count = len([t for t in self.tickets.values() if t.priority == priority])
            priority_counts[priority.value] = count
        
        return {
            "total_tickets": total,
            "by_status": status_counts,
            "by_priority": priority_counts,
            "mttr_hours": self.calculate_mttr(),
            "fcr_percentage": self.calculate_fcr(),
            "oldest_open_ticket": self._get_oldest_open_ticket()
        }
    
    def _get_oldest_open_ticket(self) -> Optional[str]:
        """Get ID of oldest open ticket"""
        open_tickets = [
            t for t in self.tickets.values()
            if t.status not in [Status.RESOLVED, Status.CLOSED]
        ]
        
        if not open_tickets:
            return None
        
        oldest = min(open_tickets, key=lambda t: t.created_at)
        return oldest.ticket_id
    
    def generate_report(self) -> str:
        """Generate text report of ticket statistics"""
        stats = self.get_ticket_stats()
        
        if "message" in stats:
            return stats["message"]
        
        report = []
        report.append("="*60)
        report.append("IT SUPPORT TICKETING SYSTEM - STATISTICS")
        report.append("="*60)
        report.append(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        report.append(f"TOTAL TICKETS: {stats['total_tickets']}")
        report.append("")
        
        report.append("BY STATUS:")
        for status, count in stats['by_status'].items():
            pct = (count / stats['total_tickets']) * 100
            report.append(f"  {status:25s} {count:3d} ({pct:5.1f}%)")
        report.append("")
        
        report.append("BY PRIORITY:")
        for priority, count in stats['by_priority'].items():
            pct = (count / stats['total_tickets']) * 100
            report.append(f"  {priority:25s} {count:3d} ({pct:5.1f}%)")
        report.append("")
        
        report.append(f"MEAN TIME TO RESOLUTION (MTTR): {stats['mttr_hours']} hours")
        report.append(f"FIRST CALL RESOLUTION (FCR): {stats['fcr_percentage']}%")
        
        if stats['oldest_open_ticket']:
            report.append(f"OLDEST OPEN TICKET: {stats['oldest_open_ticket']}")
        
        report.append("="*60)
        
        return "\n".join(report)
    
    def export_to_json(self, filename: str):
        """Export all tickets to JSON file"""
        data = {
            "export_date": datetime.datetime.now().isoformat(),
            "total_tickets": len(self.tickets),
            "tickets": [ticket.to_dict() for ticket in self.tickets.values()]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Exported {len(self.tickets)} tickets to {filename}")


def demo():
    """Demonstration of ticketing system"""
    
    print("\n" + "="*60)
    print("IT SUPPORT TICKETING SYSTEM - DEMO")
    print("="*60 + "\n")
    
    system = TicketingSystem()
    
    # Create sample tickets
    print("📝 Creating Sample Tickets...\n")
    
    ticket1 = system.create_ticket(
        title="Internet connection suddenly stopped working",
        description="Users in entire Sales department unable to access internet. Started at 9:15 AM. Affecting 45 users.",
        reporter="Jane Smith",
        reporter_email="jane.smith@company.com",
        category=Category.NETWORKING,
        priority=Priority.P1_CRITICAL
    )
    
    ticket2 = system.create_ticket(
        title="Outlook keeps saying 'Disconnected'",
        description="My Outlook shows disconnected status. Can't send/receive emails. Started after Windows update.",
        reporter="John Doe",
        reporter_email="john.doe@company.com",
        category=Category.EMAIL
    )
    
    ticket3 = system.create_ticket(
        title="Printer not responding in Conference Room B",
        description="HP LaserJet in Conf Room B not printing. Jobs queued but not printing.",
        reporter="Mary Johnson",
        reporter_email="mary.j@company.com",
        category=Category.HARDWARE
    )
    
    print("\n" + "-"*60 + "\n")
    
    # Assign tickets
    print("👤 Assigning Tickets...\n")
    system.assign_ticket(ticket1.ticket_id, "Alice Chen - Tier 2 Network Specialist")
    system.assign_ticket(ticket2.ticket_id, "Bob Williams - Tier 1 Helpdesk")
    system.assign_ticket(ticket3.ticket_id, "Carol Martinez - Tier 1 Helpdesk")
    
    print("\n" + "-"*60 + "\n")
    
    # Update statuses
    print("📊 Updating Ticket Statuses...\n")
    system.update_status(
        ticket1.ticket_id,
        Status.IN_PROGRESS,
        "Investigating network switch in Sales wing. Suspect hardware failure."
    )
    
    system.update_status(
        ticket2.ticket_id,
        Status.RESOLVED,
        "Fixed by recreating Outlook profile. User confirmed email working."
    )
    
    system.add_note(
        ticket3.ticket_id,
        "Performed printer power cycle. Test page printed successfully. Monitoring for 1 hour.",
        "Carol Martinez"
    )
    
    print("\n" + "-"*60 + "\n")
    
    # Check SLA status
    print("⏱️  SLA Breach Check...\n")
    for ticket_id in system.tickets:
        sla_status = system.check_sla_breach(ticket_id)
        print(f"Ticket: {sla_status['ticket_id']}")
        print(f"  Priority: {sla_status['priority']}")
        print(f"  Elapsed: {sla_status['elapsed_hours']} hours")
        print(f"  Resolution SLA: {sla_status['resolution_sla']['percentage']}% of target")
        
        if sla_status['should_escalate']:
            print(f"  ⚠️  AUTO-ESCALATE RECOMMENDED")
        
        print()
    
    print("-"*60 + "\n")
    
    # Generate report
    print(system.generate_report())
    
    # Export to JSON
    print("\n📁 Exporting tickets...")
    system.export_to_json("tickets_export.json")
    print("\n✅ Demo Complete!\n")


if __name__ == "__main__":
    demo()
