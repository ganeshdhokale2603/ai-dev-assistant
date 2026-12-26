import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';

@Component({
  selector: 'app-qa-summary',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule
  ],
  templateUrl: './qa-summary.component.html',
  styleUrls: ['./qa-summary.component.scss']
})
export class QaSummaryComponent {

  @Input()
  qaSummary = '';

  copy(): void {

  navigator.clipboard.writeText(
    this.qaSummary
  );
}
}