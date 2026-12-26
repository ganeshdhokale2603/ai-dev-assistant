import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

import { MatCardModule } from '@angular/material/card';
import { MatChipsModule } from '@angular/material/chips';


@Component({
  selector: 'app-ticket-summary-card',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatChipsModule
  ],
  templateUrl: './ticket-summary-card.component.html',
  styleUrls: ['./ticket-summary-card.component.scss']
})
export class TicketSummaryCardComponent {

  @Input()
  ticket = '';

  @Input()
  resolution = '';

  @Input()
  confidence = '';

  @Input()
  recommendedAction = '';

  get displayResolution(): string {
    const text = this.resolution || '';

    const match = text.match(
      /(?:PARTIALLY_IMPLEMENTED|NOT_IMPLEMENTED|IMPLEMENTED)/i
    );

    return match
      ? match[0].replaceAll('_', ' ')
      : 'UNKNOWN';
  }

}