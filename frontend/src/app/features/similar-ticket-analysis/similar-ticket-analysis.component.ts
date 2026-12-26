import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

import {
  MatCardModule
} from '@angular/material/card';


@Component({
  selector: 'app-similar-ticket-analysis',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule
  ],
  templateUrl:
    './similar-ticket-analysis.component.html'
})
export class SimilarTicketAnalysisComponent {

  @Input()
  analysis = '';
}
