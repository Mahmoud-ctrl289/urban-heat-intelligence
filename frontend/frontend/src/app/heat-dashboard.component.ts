import { Component, OnInit, AfterViewInit, ElementRef, ViewChild } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Chart } from 'chart.js/auto';

interface TemperatureReading {
  id: number;
  zone: string;
  temperature_c: number;
}

@Component({
  selector: 'app-heat-dashboard',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div style="padding: 16px; font-family: sans-serif; max-width: 720px; margin: auto;">
      <h2>Urban Heat Intelligence Dashboard</h2>

      <div style="display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 16px;">
        <div><strong>Readings:</strong> {{ readings.length }}</div>
        <div><strong>Average:</strong> {{ averageTemp | number:'1.1-1' }} °C</div>
        <div><strong>Peak:</strong> {{ peakTemp | number:'1.1-1' }} °C</div>
      </div>

      <form (submit)="onAddReading($event, zoneInput.value, tempInput.value)" style="display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 16px;">
        <input #zoneInput type="text" placeholder="Zone (e.g. Nasr City)" required />
        <input #tempInput type="number" step="0.1" placeholder="Temp (°C)" required />
        <button type="submit">Add Reading</button>
      </form>

      <canvas #heatChart height="180"></canvas>

      <ul style="margin-top: 16px;">
        <li *ngFor="let item of readings">
          {{ item.zone }} — <strong>{{ item.temperature_c }} °C</strong>
        </li>
      </ul>
    </div>
  `
})
export class HeatDashboardComponent implements OnInit, AfterViewInit {
  @ViewChild('heatChart') heatChartRef?: ElementRef<HTMLCanvasElement>;

  readings: TemperatureReading[] = [
    { id: 1, zone: 'Nasr City', temperature_c: 39.5 },
    { id: 2, zone: 'Maadi', temperature_c: 36.8 },
    { id: 3, zone: 'New Cairo', temperature_c: 41.2 }
  ];

  private chart?: Chart;
  private readonly apiBase = 'http://localhost:8000';

  get averageTemp(): number {
    if (!this.readings.length) return 0;
    const sum = this.readings.reduce((acc, r) => acc + r.temperature_c, 0);
    return sum / this.readings.length;
  }

  get peakTemp(): number {
    if (!this.readings.length) return 0;
    return Math.max(...this.readings.map((r) => r.temperature_c));
  }

  ngOnInit(): void {
    this.loadReadingsFromApi();
  }

  ngAfterViewInit(): void {
    this.renderChart();
  }

  async loadReadingsFromApi(): Promise<void> {
    try {
      const res = await fetch(`${this.apiBase}/temperatures`);
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data.readings) && data.readings.length > 0) {
          this.readings = data.readings;
          this.renderChart();
        }
      }
    } catch {
      // نبقي على القراءات الحالية إذا لم يكن السيرفر المحلي قيد التشغيل
    }
  }

  async onAddReading(event: Event, zone: string, tempStr: string): Promise<void> {
    event.preventDefault();
    const cleanZone = zone.trim();
    const tempVal = parseFloat(tempStr);
    if (!cleanZone || Number.isNaN(tempVal)) return;

    const newItem: TemperatureReading = {
      id: Date.now(),
      zone: cleanZone,
      temperature_c: tempVal
    };

    try {
      const res = await fetch(`${this.apiBase}/temperatures`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ zone: cleanZone, temperature_c: tempVal })
      });
      if (res.ok) {
        const created = await res.json();
        if (created.id) newItem.id = created.id;
      }
    } catch {
      // نحدّث الواجهة محليًا حتى في حال عدم تشغيل الـ Backend
    }

    this.readings = [newItem, ...this.readings];
    this.renderChart();
  }

  private renderChart(): void {
    if (!this.heatChartRef) return;
    this.chart?.destroy();

    this.chart = new Chart(this.heatChartRef.nativeElement, {
      type: 'bar',
      data: {
        labels: this.readings.map((r) => r.zone),
        datasets: [
          {
            label: 'Temperature (°C)',
            data: this.readings.map((r) => r.temperature_c)
          }
        ]
      }
    });
  }
}

