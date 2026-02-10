terraform {
  required_version = ">= 1.6.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

variable "challenge_id" { type = string }
variable "user_id" { type = string }
variable "workspace" { type = string }

resource "google_compute_firewall" "challenge" {
  name    = "cerberus-${var.challenge_id}-${var.user_id}"
  network = "default"
  allow {
    protocol = "tcp"
    ports    = ["22"]
  }
  source_ranges = ["10.0.0.0/8"]
}
