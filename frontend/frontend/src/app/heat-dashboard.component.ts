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
    <div style="padding: 16px; font-family: sans-serif;">
      <h2>Urban Heat Intelligence</h2>
      <p>Total readings: {{ readings.length }}</p>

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

  ngOnInit(): void {
    this.loadReadingsFromApi();
  }

  ngAfterViewInit(): void {
    this.renderChart();
  }

  async loadReadingsFromApi(): Promise<void> {
    try {
      const res = await fetch('http://localhost:8000/temperatures');
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data.readings) && data.readings.length > 0) {
          this.readings = data.readings;
          this.renderChart();
        }
      }
    } catch {
      // نبقي على القراءات المبدئية إذا لم يكن السيرفر المحلي قيد التشغيل
    }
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
