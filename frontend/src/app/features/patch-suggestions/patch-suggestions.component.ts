import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';

@Component({
  selector: 'app-patch-suggestions',
  standalone: true,
  imports: [CommonModule,MatCardModule,
    MatButtonModule],
  templateUrl: './patch-suggestions.component.html'
})
export class PatchSuggestionsComponent {

  @Input()
  patch = '';

  copy(): void {

    navigator.clipboard.writeText(
      this.patch
    );
  }
}