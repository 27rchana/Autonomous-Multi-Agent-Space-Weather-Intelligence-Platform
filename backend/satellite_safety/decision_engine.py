"""Autonomous satellite safety decision engine."""

from typing import Dict, List, Any
import math


class ActivityReduction:
    """Determines satellite activity reduction strategies."""

    @staticmethod
    def generate(
        flare_intensity: float,
        radiation_risk: float,
        geomagnetic_probability: float,
    ) -> Dict[str, Any]:
        """
        Generate activity reduction recommendations based on threat levels.
        
        Args:
            flare_intensity: 0-1 scale (0=none, 1=extreme)
            radiation_risk: 0-1 scale (0=none, 1=extreme)
            geomagnetic_probability: 0-1 scale (0=no chance, 1=certain)
        
        Returns:
            Dict with reduction strategies and affected operations
        """
        # Calculate combined threat score
        threat_score = (
            flare_intensity * 0.4 + radiation_risk * 0.35 + geomagnetic_probability * 0.25
        )

        # Determine severity and reduction level
        if threat_score < 0.2:
            reduction_level = "NONE"
            percentage = 0
            duration_hours = 0
        elif threat_score < 0.4:
            reduction_level = "MINIMAL"
            percentage = 15
            duration_hours = 2
        elif threat_score < 0.6:
            reduction_level = "MODERATE"
            percentage = 35
            duration_hours = 4
        elif threat_score < 0.8:
            reduction_level = "SIGNIFICANT"
            percentage = 60
            duration_hours = 8
        else:
            reduction_level = "CRITICAL"
            percentage = 85
            duration_hours = 12

        # Determine affected operations
        affected_operations = []
        if flare_intensity > 0.3:
            affected_operations.extend(
                ["High-frequency transmission", "Real-time imaging", "Navigation refinement"]
            )
        if radiation_risk > 0.4:
            affected_operations.extend(
                ["Scientific data collection", "Sensor calibration", "Thermal control optimization"]
            )
        if geomagnetic_probability > 0.5:
            affected_operations.extend(
                ["Orbit adjustment maneuvers", "Inter-satellite communication", "Attitude corrections"]
            )

        # Specific reduction strategies
        strategies = []
        if reduction_level != "NONE":
            strategies.append(
                f"Reduce data transmission rate by {percentage}% during high-risk window"
            )
            strategies.append("Halt non-critical sensor operations to reduce power draw")
            if percentage >= 35:
                strategies.append("Switch to autonomous operation mode for core systems")
            if percentage >= 60:
                strategies.append("Disable non-essential payloads and enter safe mode")
            if percentage >= 85:
                strategies.append("Initiate full power-down sequence for non-critical systems")

        return {
            "threat_score": threat_score,
            "reduction_level": reduction_level,
            "reduction_percentage": percentage,
            "estimated_duration_hours": duration_hours,
            "affected_operations": affected_operations,
            "reduction_strategies": strategies,
        }


class CommunicationRerouting:
    """Determines communication path optimization and rerouting."""

    @staticmethod
    def generate(
        flare_intensity: float,
        radiation_risk: float,
        geomagnetic_probability: float,
    ) -> Dict[str, Any]:
        """
        Generate communication rerouting recommendations.
        
        Args:
            flare_intensity: 0-1 scale
            radiation_risk: 0-1 scale
            geomagnetic_probability: 0-1 scale
        
        Returns:
            Dict with communication strategies and affected bands
        """
        # Assess communication disruption risk
        comm_risk = (
            flare_intensity * 0.3 + radiation_risk * 0.4 + geomagnetic_probability * 0.3
        )

        # Identify affected frequency bands
        affected_bands = []
        if flare_intensity > 0.4:
            affected_bands.extend(["HF (3-30 MHz)", "VHF (30-300 MHz)"])
        if radiation_risk > 0.5:
            affected_bands.extend(["L-band (1-2 GHz) - GPS signals"])
        if geomagnetic_probability > 0.6:
            affected_bands.extend(["VLF (3-30 kHz)", "ELF (extremely low frequency)"])

        # Rerouting strategies
        strategies = []
        priority_routes = []

        if comm_risk < 0.3:
            reroute_level = "MINIMAL"
            strategies.append("Maintain current communication schedule with standard redundancy")
            priority_routes = ["Primary ground station", "Backup ground station"]
        elif comm_risk < 0.5:
            reroute_level = "MODERATE"
            strategies.append("Switch to Ka-band communications (higher frequency)")
            strategies.append("Activate secondary ground stations in different hemispheres")
            strategies.append("Reduce communication window duration by 20%")
            priority_routes = ["Ka-band relay", "Secondary ground station A", "Secondary ground station B"]
        elif comm_risk < 0.75:
            reroute_level = "SIGNIFICANT"
            strategies.append("Route all traffic through Ka-band/Q-band systems")
            strategies.append("Establish redundant communication paths across all satellites")
            strategies.append("Activate relay satellites for signal strengthening")
            strategies.append("Buffer critical messages for delayed transmission")
            priority_routes = [
                "Ka-band primary",
                "Relay satellite constellation",
                "Tertiary ground station",
            ]
        else:
            reroute_level = "CRITICAL"
            strategies.append("Emergency: Switch to hardened communication protocols")
            strategies.append("Activate satellite relay network for all traffic")
            strategies.append("Store-and-forward messaging for all non-real-time data")
            strategies.append("Minimal acknowledgment-only mode for ground commands")
            priority_routes = ["Hardened relay network", "Emergency ground station"]

        return {
            "communication_risk": comm_risk,
            "reroute_level": reroute_level,
            "affected_frequency_bands": affected_bands,
            "rerouting_strategies": strategies,
            "priority_routes": priority_routes,
        }


class BackupSystemActivation:
    """Determines backup system activation timing and strategy."""

    @staticmethod
    def generate(
        flare_intensity: float,
        radiation_risk: float,
        geomagnetic_probability: float,
    ) -> Dict[str, Any]:
        """
        Generate backup system activation recommendations.
        
        Args:
            flare_intensity: 0-1 scale
            radiation_risk: 0-1 scale
            geomagnetic_probability: 0-1 scale
        
        Returns:
            Dict with backup activation strategy
        """
        # Calculate system stress index
        stress_index = (
            flare_intensity * 0.4 + radiation_risk * 0.35 + geomagnetic_probability * 0.25
        )

        # Determine backup activation level
        if stress_index < 0.25:
            activation_level = "STANDBY"
            activation_time = "No immediate action needed"
            pre_activate = False
        elif stress_index < 0.45:
            activation_level = "ALERT"
            activation_time = "Prepare for activation within 30 minutes"
            pre_activate = True
        elif stress_index < 0.65:
            activation_level = "PRE-ACTIVATE"
            activation_time = "Begin warm-up sequence immediately"
            pre_activate = True
        elif stress_index < 0.85:
            activation_level = "ACTIVE"
            activation_time = "Activate all backup systems now"
            pre_activate = True
        else:
            activation_level = "FULL_REDUNDANCY"
            activation_time = "Full redundancy mode - all systems online"
            pre_activate = True

        # Backup systems to consider
        backup_systems = {
            "Power Distribution": {
                "status": "Ready",
                "switchover_time_sec": 2,
                "effectiveness": 95,
            },
            "Thermal Management": {
                "status": "Ready",
                "switchover_time_sec": 5,
                "effectiveness": 88,
            },
            "Attitude Control": {
                "status": "Ready",
                "switchover_time_sec": 3,
                "effectiveness": 92,
            },
            "Data Storage": {"status": "Ready", "switchover_time_sec": 1, "effectiveness": 99},
            "Communications": {
                "status": "Ready",
                "switchover_time_sec": 4,
                "effectiveness": 90,
            },
            "Propulsion": {"status": "Ready", "switchover_time_sec": 10, "effectiveness": 85},
        }

        # Systems to activate based on threat
        systems_to_activate = []
        if flare_intensity > 0.3:
            systems_to_activate.extend(["Power Distribution", "Thermal Management"])
        if radiation_risk > 0.4:
            systems_to_activate.extend(["Data Storage", "Communications"])
        if geomagnetic_probability > 0.5:
            systems_to_activate.extend(["Attitude Control", "Propulsion"])

        # Activation sequence
        activation_sequence = [
            {
                "system": system,
                "order": idx + 1,
                "delay_from_start_sec": idx * 3,
                **backup_systems[system],
            }
            for idx, system in enumerate(systems_to_activate)
        ]

        return {
            "stress_index": stress_index,
            "activation_level": activation_level,
            "activation_time": activation_time,
            "pre_activation_required": pre_activate,
            "backup_systems_status": backup_systems,
            "systems_to_activate": systems_to_activate,
            "activation_sequence": activation_sequence,
            "total_activation_time_sec": max(
                (s["delay_from_start_sec"] + s["switchover_time_sec"])
                for s in activation_sequence
            )
            if activation_sequence
            else 0,
        }


class SafeOperatingWindows:
    """Determines safe operating windows for satellite activities."""

    @staticmethod
    def generate(
        flare_intensity: float,
        radiation_risk: float,
        geomagnetic_probability: float,
    ) -> Dict[str, Any]:
        """
        Generate safe operating windows and activity schedule.
        
        Args:
            flare_intensity: 0-1 scale
            radiation_risk: 0-1 scale
            geomagnetic_probability: 0-1 scale
        
        Returns:
            Dict with safe window recommendations and activity schedule
        """
        # Calculate threat persistence
        peak_threat = max(flare_intensity, radiation_risk, geomagnetic_probability)

        # Estimate threat duration (hours)
        if peak_threat < 0.3:
            threat_duration = 1
            recovery_time = 2
        elif peak_threat < 0.5:
            threat_duration = 3
            recovery_time = 4
        elif peak_threat < 0.7:
            threat_duration = 6
            recovery_time = 8
        elif peak_threat < 0.9:
            threat_duration = 12
            recovery_time = 16
        else:
            threat_duration = 24
            recovery_time = 24

        # Define safe windows
        safe_windows = [
            {
                "window_name": "Critical Operations Window",
                "start_hour_from_now": threat_duration,
                "duration_hours": recovery_time * 0.5,
                "priority_level": "HIGH",
                "operations": [
                    "Satellite maneuvers",
                    "Major sensor operations",
                    "Long-duration transmissions",
                ],
                "confidence": 95,
            },
            {
                "window_name": "Non-Critical Operations Window",
                "start_hour_from_now": 1,
                "duration_hours": threat_duration * 0.3,
                "priority_level": "MEDIUM",
                "operations": [
                    "Routine maintenance",
                    "Data validation",
                    "System checks",
                ],
                "confidence": 70,
            },
            {
                "window_name": "Full Recovery Window",
                "start_hour_from_now": threat_duration + recovery_time,
                "duration_hours": float("inf"),
                "priority_level": "UNLIMITED",
                "operations": ["All operations"],
                "confidence": 99,
            },
        ]

        # Activity recommendations by time period
        activity_schedule = []

        # Period 1: Current threat window
        activity_schedule.append(
            {
                "period": "IMMEDIATE (0-1 hour)",
                "threat_level": "CRITICAL" if peak_threat > 0.7 else "ELEVATED",
                "recommended_actions": [
                    "Activate passive monitoring only",
                    "Switch to battery power mode",
                    "Cease non-essential operations",
                    "Position for optimal protection",
                ],
                "allowed_data_rate": "10%" if peak_threat > 0.7 else "30%",
            }
        )

        # Period 2: During main threat window
        activity_schedule.append(
            {
                "period": f"THREAT PERIOD (1-{threat_duration} hours)",
                "threat_level": "HIGH",
                "recommended_actions": [
                    "Maintain safe mode operations",
                    "Execute only critical commands",
                    "Monitor radiation environment",
                    "Prepare for emergency response",
                ],
                "allowed_data_rate": "20%" if peak_threat > 0.7 else "50%",
            }
        )

        # Period 3: Recovery period
        activity_schedule.append(
            {
                "period": f"RECOVERY ({threat_duration}-{threat_duration + recovery_time} hours)",
                "threat_level": "MODERATE",
                "recommended_actions": [
                    "Gradual return to normal operations",
                    "Verify all systems functionality",
                    "Continue enhanced monitoring",
                    "Prepare detailed event report",
                ],
                "allowed_data_rate": "75%",
            }
        )

        # Period 4: Normal operations
        activity_schedule.append(
            {
                "period": f"NORMAL (>{threat_duration + recovery_time} hours)",
                "threat_level": "LOW",
                "recommended_actions": [
                    "Resume full operational schedule",
                    "Perform system diagnostics",
                    "Archive event data",
                    "Reset to standard monitoring",
                ],
                "allowed_data_rate": "100%",
            }
        )

        return {
            "peak_threat_level": peak_threat,
            "estimated_threat_duration_hours": threat_duration,
            "estimated_recovery_time_hours": recovery_time,
            "total_impact_window_hours": threat_duration + recovery_time,
            "safe_operating_windows": safe_windows,
            "activity_schedule": activity_schedule,
        }


class SatelliteSafetyEngine:
    """Main orchestrator for satellite safety decisions."""

    @staticmethod
    def analyze_and_decide(
        flare_intensity: float, radiation_risk: float, geomagnetic_probability: float
    ) -> Dict[str, Any]:
        """
        Generate comprehensive satellite safety decisions.
        
        Args:
            flare_intensity: 0-1 scale
            radiation_risk: 0-1 scale
            geomagnetic_probability: 0-1 scale
        
        Returns:
            Comprehensive safety recommendations
        """
        # Calculate overall threat level
        overall_threat = (
            flare_intensity * 0.4 + radiation_risk * 0.35 + geomagnetic_probability * 0.25
        )

        # Determine emergency level
        if overall_threat < 0.2:
            emergency_level = "NORMAL"
            emergency_color = "green"
        elif overall_threat < 0.4:
            emergency_level = "CAUTION"
            emergency_color = "yellow"
        elif overall_threat < 0.6:
            emergency_level = "WARNING"
            emergency_color = "orange"
        elif overall_threat < 0.8:
            emergency_level = "ALERT"
            emergency_color = "red"
        else:
            emergency_level = "CRITICAL"
            emergency_color = "darkred"

        # Generate all recommendation categories
        activity_reduction = ActivityReduction.generate(
            flare_intensity, radiation_risk, geomagnetic_probability
        )
        communication_rerouting = CommunicationRerouting.generate(
            flare_intensity, radiation_risk, geomagnetic_probability
        )
        backup_activation = BackupSystemActivation.generate(
            flare_intensity, radiation_risk, geomagnetic_probability
        )
        safe_windows = SafeOperatingWindows.generate(
            flare_intensity, radiation_risk, geomagnetic_probability
        )

        # Generate executive summary
        summary_points = []
        if emergency_level in ("ALERT", "CRITICAL"):
            summary_points.append(
                f"IMMEDIATE ACTION REQUIRED: Overall threat level is {emergency_level}"
            )
        if activity_reduction["reduction_level"] != "NONE":
            summary_points.append(
                f"Satellite activity reduction recommended: {activity_reduction['reduction_level']}"
            )
        if communication_rerouting["reroute_level"] != "MINIMAL":
            summary_points.append(
                f"Communication rerouting required: {communication_rerouting['reroute_level']}"
            )
        if backup_activation["pre_activation_required"]:
            summary_points.append(
                f"Backup systems status: {backup_activation['activation_level']}"
            )

        summary_points.append(
            f"Estimated impact window: {safe_windows['total_impact_window_hours']} hours"
        )

        return {
            "overall_threat_level": overall_threat,
            "emergency_level": emergency_level,
            "emergency_color": emergency_color,
            "summary": summary_points,
            "inputs": {
                "flare_intensity": flare_intensity,
                "radiation_risk": radiation_risk,
                "geomagnetic_probability": geomagnetic_probability,
            },
            "activity_reduction": activity_reduction,
            "communication_rerouting": communication_rerouting,
            "backup_system_activation": backup_activation,
            "safe_operating_windows": safe_windows,
        }
