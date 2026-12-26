import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';


@Component({
  selector: 'app-resolution-card',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule
  ],
  templateUrl: './resolution-card.component.html',
  styleUrls: ['./resolution-card.component.scss']
})
export class ResolutionCardComponent {

  @Input()
  resolution = '';

  get statusClass(): string {
    const text = (this.resolution || '').toUpperCase();

    if (text.includes('NOT_IMPLEMENTED')) {
      return 'not-implemented';
    }

    if (text.includes('PARTIALLY_IMPLEMENTED')) {
      return 'partial';
    }

    if (text.includes('IMPLEMENTED')) {
      return 'implemented';
    }

    return 'unknown';
  }

  get displayStatus(): string {
    const match = (this.resolution || '').match(
      /(?:PARTIALLY_IMPLEMENTED|NOT_IMPLEMENTED|IMPLEMENTED)/i
    );

    return match
      ? match[0].replaceAll('_', ' ')
      : 'UNKNOWN';
  }
}
